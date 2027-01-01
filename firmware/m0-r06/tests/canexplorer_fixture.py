"""Feed C-encoded USB capture records into CANExplorer's live Socketcand source."""

import argparse
import asyncio
import json
from pathlib import Path
import socket
import sys
from threading import Thread

from can_explorer.core.bus.sources import BusConfig, LiveSource

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from usb_bridge import CaptureBridge, decode, timing


FRAMES_PER_CHANNEL = 32


async def read_frames(source, target):
    results = []
    async for batch in source.batches():
        results.extend(batch)
        if len(results) >= target:
            return results
    raise AssertionError("Stream ended before all fixture frames arrived")


def assert_frames(messages, channel, start):
    assert len(messages) == FRAMES_PER_CHANNEL
    for index, message in enumerate(messages):
        kind = index % 4
        extended = kind in (1, 2)
        fd = kind in (1, 3)
        identifier = (0x18A00000 + 4096 * channel + index if extended
                      else 0x100 + 64 * channel + index)
        size = (8, 64, 0, 12)[kind]
        expected = bytes((channel * 19 + index * 7 + i) % 256 for i in range(size))
        assert message.channel == f"can{channel}" or message.channel is None
        assert message.arbitration_id == identifier
        assert message.is_extended_id == extended
        assert message.is_fd == fd
        assert message.bitrate_switch == (kind == 1)
        assert message.error_state_indicator == (kind == 1)
        assert message.dlc == size and message.data == expected
        assert abs(message.timestamp - (start + index / 1000)) <= 0.000001


def assert_read_only(port):
    with socket.create_connection(("127.0.0.1", port), timeout=3) as connection:
        assert connection.recv(128) == b"< hi >"
        connection.sendall(b"< open can0 >")
        assert connection.recv(128) == b"< ok >"
        connection.sendall(b"< rawmode >")
        assert connection.recv(128) == b"< ok >"
        connection.sendall(b"< fdsend 00000123 00 1 aa >")
        assert connection.recv(128) == b""


async def verify(path, count):
    records = path.read_bytes()
    assert len(records) == count * FRAMES_PER_CHANNEL * 76
    assert len(timing(500_000)) == len(timing(2_000_000, True)) == 20
    try:
        decode(records[:30], count, fd_enabled=True)
    except ValueError:
        pass
    else:
        raise AssertionError("A truncated USB record was accepted")

    with CaptureBridge(count, True, port=0) as bridge:
        port = bridge.server_address[1]
        server = Thread(target=bridge.serve_forever, daemon=True)
        server.start()
        sources = []
        try:
            assert_read_only(port)
            loop = asyncio.get_running_loop()
            for channel in range(count):
                source = LiveSource(BusConfig(
                    interface="socketcand", channel=f"can{channel}", bitrate=500_000,
                    fd=True, data_bitrate=2_000_000, host="127.0.0.1", port=port,
                ))
                source.open(loop)
                sources.append(source)
            start = 1_797_000_000.0
            offered = [0] * count
            readers = [read_frames(source, FRAMES_PER_CHANNEL) for source in sources]
            for offset in range(0, len(records), 76):
                record = records[offset:offset + 76]
                channel = record[9]
                bridge.ingest(record, start + offered[channel] / 1000)
                offered[channel] += 1
            streams = await asyncio.wait_for(asyncio.gather(*readers), timeout=5)
            for channel, stream in enumerate(streams):
                assert_frames(stream, channel, start)
            assert all(bridge.received[name] == FRAMES_PER_CHANNEL for name in bridge.channels)
            assert not bridge.backpressure and not bridge.skipped and not bridge.overflow
            return {
                "scope": "synthetic USB-frame fixture into CANExplorer live source",
                "physical_usb_verified": False,
                "frames_by_channel": dict(bridge.received),
                "malformed_record_rejected": True,
                "send_command_rejected": True,
                "all_ids_flags_payloads_timestamps_match": True,
            }
        finally:
            for source in sources:
                source.close()
            bridge.shutdown()
            server.join()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--channels", type=int, choices=(2, 4), required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(asyncio.run(verify(args.fixture, args.channels)), indent=2)
    if args.output:
        args.output.write_text(result + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
