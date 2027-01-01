"""Serve receive-only Modular OBD R06 USB capture on local Socketcand."""

import argparse
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass
from queue import Empty, Full, Queue
import select
import socketserver
import struct
from threading import Lock, Thread
import time

USB_NAME = "Modular OBD R06 Receive"
HOST_FORMAT, BITTIMING, MODE, CONFIG, DATA_BITTIMING, COUNTERS = 0, 1, 2, 5, 10, 0xA0
LISTEN, FD = 1, 1 << 8
OVERFLOW, FDF, BRS, ESI = 1, 2, 4, 8
EFF, RTR, ERR = 1 << 31, 1 << 30, 1 << 29
DLC_LENGTH = (0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64)
CLOCK = 40_000_000


@dataclass(frozen=True)
class Capture:
    channel: int
    can_id: int
    flags: int
    data: bytes

    def socketcand(self, timestamp):
        extended = self.can_id & EFF
        identifier = f"{self.can_id & 0x1fffffff:08x}" if extended else f"{self.can_id:03x}"
        payload = self.data.hex()
        if self.flags & FDF:
            flags = (1 if self.flags & BRS else 0) | (2 if self.flags & ESI else 0)
            return f"< fdframe {identifier} {flags:02x} {timestamp:.6f} {payload} >".encode("ascii")
        return f"< frame {identifier} {timestamp:.6f} {payload} >".encode("ascii")


def decode(packet, channel_count, fd_enabled):
    expected_size = 76 if fd_enabled else 20
    if len(packet) != expected_size:
        raise ValueError(f"Received {len(packet)} USB bytes, expected {expected_size}")
    echo, can_id, dlc, channel, flags, reserved = struct.unpack_from("<IIBBBB", packet)
    if echo != 0xFFFFFFFF or channel >= channel_count or reserved or flags & ~15:
        raise ValueError("Invalid gs_usb capture header")
    fd = bool(flags & FDF)
    if fd and (not fd_enabled or dlc >= len(DLC_LENGTH) or can_id & (RTR | ERR)):
        raise ValueError("Invalid CAN FD frame")
    if not fd and (dlc > 8 or flags & (BRS | ESI)):
        raise ValueError("Invalid classic CAN frame")
    if not can_id & (EFF | ERR) and can_id & 0x1FFFF800:
        raise ValueError("Invalid standard CAN identifier")
    length = DLC_LENGTH[dlc]
    return Capture(channel, can_id, flags, bytes(packet[12:12 + length]))


def timing(bitrate, data_phase=False):
    seg1_range, seg2_max, brp_max = ((1, 32), 16, 32) if data_phase else ((2, 256), 128, 256)
    maximum = 8_000_000 if data_phase else 1_000_000
    if not 0 < bitrate <= maximum:
        raise ValueError(f"Invalid {'FD data' if data_phase else 'nominal'} bitrate {bitrate}")
    candidates = []
    for brp in range(1, brp_max + 1):
        total, remainder = divmod(CLOCK, bitrate * brp)
        if remainder:
            continue
        for seg2 in range(1, seg2_max + 1):
            seg1 = total - seg2 - 1
            if seg1_range[0] <= seg1 <= seg1_range[1]:
                priority = (abs((1 + seg1) / total - 0.8), -total)
                values = (0, seg1, seg2, min(4, seg2), brp)
                candidates.append((priority, values))
    if not candidates:
        raise ValueError(f"No exact 40 MHz timing for {bitrate} bit/s")
    return struct.pack("<5I", *min(candidates)[1])


class CaptureBridge(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, count, fd_enabled, port=29536):
        super().__init__(("127.0.0.1", port), SocketcandClient)
        self.channels = {f"can{i}": set() for i in range(count)}
        self.count = count
        self.fd_enabled = fd_enabled
        self.lock = Lock()
        self.received = Counter()
        self.overflow = Counter()
        self.skipped = Counter()
        self.backpressure = Counter()

    @contextmanager
    def subscribe(self, name):
        frames = Queue(maxsize=512)
        with self.lock:
            self.channels[name].add(frames)
        try:
            yield frames
        finally:
            with self.lock:
                self.channels[name].discard(frames)

    def ingest(self, packet, timestamp):
        capture = decode(packet, self.count, self.fd_enabled)
        name = f"can{capture.channel}"
        with self.lock:
            self.received[name] += 1
            if capture.flags & OVERFLOW:
                self.overflow[name] += 1
            # CANExplorer's classic Socketcand parser does not preserve RTR.
            if capture.can_id & (RTR | ERR):
                self.skipped[name] += 1
                return
            message = capture.socketcand(timestamp)
            for frames in self.channels[name]:
                try:
                    frames.put_nowait(message)
                except Full:
                    self.backpressure[name] += 1


class SocketcandClient(socketserver.BaseRequestHandler):
    def handle(self):
        sock = self.request
        try:
            sock.settimeout(3)
            sock.sendall(b"< hi >")
            command = self._command().split()
            if len(command) != 4 or command[:2] != [b"<", b"open"] or command[-1] != b">":
                return
            channel = command[2].decode("ascii")
            if channel not in self.server.channels:
                return
            sock.sendall(b"< ok >")
            if self._command() != b"< rawmode >":
                return
            with self.server.subscribe(channel) as frames:
                sock.sendall(b"< ok >")
                while True:
                    if select.select([sock], [], [], 0)[0]:
                        return  # End the session on any post-handshake command, including send.
                    try:
                        sock.sendall(frames.get(timeout=0.1))
                    except Empty:
                        continue
        except (OSError, UnicodeError):
            return

    def _command(self):
        data = bytearray()
        while len(data) < 64:
            byte = self.request.recv(1)
            if not byte:
                break
            data.extend(byte)
            if byte == b">":
                break
        return bytes(data)


def open_usb(vid, pid):
    import libusb_package
    import usb.core

    backend = libusb_package.get_libusb1_backend()
    if backend is None:
        raise ValueError("libusb backend unavailable")
    devices = [
        dev for dev in usb.core.find(find_all=True, idVendor=vid, idProduct=pid, backend=backend)
        if dev.product == USB_NAME
    ]
    if len(devices) != 1:
        raise ValueError(f"Expected one {USB_NAME} unit, found {len(devices)}")
    device = devices[0]
    if device.get_active_configuration().bConfigurationValue != 1:
        raise ValueError("USB configuration 1 is not active")
    import usb.util
    usb.util.claim_interface(device, 0)
    return device


def capture_usb(device, bridge, rates):
    import usb.core
    import usb.util

    started = []
    byte_count = 76 if bridge.fd_enabled else 20

    def write(request, channel, data):
        if device.ctrl_transfer(0x41, request, channel, 0, data, timeout=1000) != len(data):
            raise ValueError(f"Short control write for request {request} on can{channel}")

    try:
        write(HOST_FORMAT, 1, struct.pack("<I", 0xBEEF))
        config = bytes(device.ctrl_transfer(0xC1, CONFIG, 1, 0, 12, timeout=1000))
        if len(config) != 12 or config[3] + 1 != bridge.count:
            raise ValueError("USB channel profile mismatch")
        for channel, (nominal, data) in enumerate(rates):
            write(MODE, channel, struct.pack("<II", 0, 0))
            write(BITTIMING, channel, timing(nominal))
            if bridge.fd_enabled:
                write(DATA_BITTIMING, channel, timing(data, data_phase=True))
            try:
                write(MODE, channel, struct.pack("<II", 1, LISTEN | (FD if bridge.fd_enabled else 0)))
            except usb.core.USBError as exc:
                raise ValueError(f"can{channel} refused listen mode. Check its power and board profile.") from exc
            started.append(channel)

        print(f"Listening on 127.0.0.1:{bridge.server_address[1]} for {', '.join(bridge.channels)}", flush=True)
        while True:
            try:
                packet = device.read(0x81, byte_count, timeout=250)
            except usb.core.USBTimeoutError:
                continue
            bridge.ingest(packet, time.time())
    finally:
        for channel in started:
            try:
                counters = bytes(device.ctrl_transfer(0xC1, COUNTERS, channel, 0, 12, timeout=300))
                if len(counters) == 12:
                    received, dropped, overruns = struct.unpack("<III", counters)
                    print(f"can{channel} MCU received={received} queue_drops={dropped} fifo_overruns={overruns}")
            except usb.core.USBError:
                pass
            try:
                write(MODE, channel, struct.pack("<II", 0, 0))
            except (usb.core.USBError, ValueError):
                pass
        usb.util.dispose_resources(device)
        for name in bridge.channels:
            print(f"{name} bridge received={bridge.received[name]} overflow_flags={bridge.overflow[name]} "
                  f"unsupported_frames={bridge.skipped[name]} client_drops={bridge.backpressure[name]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channels", type=int, choices=(2, 4), required=True)
    parser.add_argument("--classic", action="store_true", help="disable CAN FD")
    parser.add_argument("--port", type=int, default=29536)
    parser.add_argument("--vid", type=lambda value: int(value, 16), default=0x1D50)
    parser.add_argument("--pid", type=lambda value: int(value, 16), default=0x606F)
    parser.add_argument("--timing", action="append", default=[], metavar="CH:NOMINAL:DATA",
                        help="override a channel's default 500000:2000000 timing (channel is zero-based)")
    args = parser.parse_args()
    rates = [(500_000, 2_000_000) for _ in range(args.channels)]
    try:
        for override in args.timing:
            channel, nominal, data = (int(part) for part in override.split(":"))
            if not 0 <= channel < args.channels:
                raise ValueError(f"Unavailable channel can{channel}")
            timing(nominal)
            if not args.classic:
                timing(data, data_phase=True)
            rates[channel] = nominal, data
    except ValueError as exc:
        parser.error(str(exc))

    import usb.core

    try:
        with CaptureBridge(args.channels, not args.classic, args.port) as bridge:
            device = open_usb(args.vid, args.pid)
            worker = Thread(target=bridge.serve_forever, daemon=True)
            worker.start()
            try:
                capture_usb(device, bridge, rates)
            finally:
                bridge.shutdown()
                worker.join()
    except KeyboardInterrupt:
        return
    except (ValueError, OSError, usb.core.USBError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
