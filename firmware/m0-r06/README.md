# R06 USB capture firmware

R06A carries the M463SGCAE, USB-C connection and two isolated CAN receivers. The UNO Q is optional for standalone USB capture. CAN34-R02 adds two receive channels through J8. The expansion needs its own regulated 5 V feed and the documented 3.3 V host VIO reference. J8 ships unpopulated in the R06A quote.

| Image | CANExplorer channels | Hardware |
| --- | --- | --- |
| `m0-r06-listen-2ch` | `can0`, `can1` | R06A isolated CAN 1 and 2 |
| `m0-r06-listen-4ch` | `can0` through `can3` | R06A plus CAN34-R02 isolated CAN 3 and 4 |

Both profiles require controller listen-only mode. The companion can negotiate a private receive-record trailer with MCU FIFO-service milliseconds and a per-channel accepted-frame sequence. Legacy records remain 20 bytes in Classical CAN mode and 76 bytes in FD mode. Opted-in records are 28 and 84 bytes. [Protocol and source credits](https://github.com/bgrubbs1/Modular-OBD-Software/blob/main/docs/receive-metadata.md) The M463 keeps its CAN transmit pins at their input defaults. The expansion uses two MCP2518FD controllers in listen-only mode. USB and Socketcand transmit requests have no forwarding path to a CAN controller.

## Build

Use the [Nuvoton M460 BSP](https://github.com/OpenNuvoton/M460BSP/tree/17e0321b3566718f6ac993c8a16510045272e8b5) at `17e0321b3566718f6ac993c8a16510045272e8b5` and Arm GNU GCC. Run the following from the repository root on Windows.

```powershell
python .\firmware\m0-r06\build.py --sdk D:\M460BSP --toolchain D:\Toolchains\arm-gnu-toolchain-12.2.mpacbti-rel1\bin --output .\m0-build --bench-id
```

The build emits ELF, BIN, Intel HEX, linker maps and BIN hashes. `--bench-id` reuses the earlier lab identity `1d50:606f` and is for isolated bench use. A distribution image requires an assigned `--usb-id VID:PID`.

## CANExplorer on Windows

For PC installs and software contributions, use the [dedicated Modular OBD Software repository](https://github.com/bgrubbs1/Modular-OBD-Software). It provides a portable Windows setup and launchers for one, two or four channels. The firmware snapshot below documents the original bridge for this revision.

The [local bridge](usb_bridge.py) needs [PyUSB and libusb-package](requirements-host.txt). With the R06A powered from a data-capable USB-C connection, start the bridge from the repo root.

```powershell
python .\firmware\m0-r06\usb_bridge.py --channels 2
```

Use `--channels 4` with the four-channel image and a powered, qualified CAN34-R02 bench setup. The USB-C source must satisfy the carrier’s high-current detection for CAN 2. The bridge opens each channel in listen mode at 500 kbit/s nominal and 2 Mbit/s FD data by default. `--timing 1:250000:2000000` overrides one channel using its zero-based name. `--classic` selects classic CAN.

Open one `SocketCanDaemonBus` connection per channel in CANExplorer using `127.0.0.1`, port `29536` and the appropriate `canN` channel. Enable CAN FD when the bridge runs in FD mode. The bridge listens on loopback, uses host arrival time, and reports device queue and FIFO counters at shutdown. A send command closes that client session. Its classic Socketcand path skips RTR and error frames and reports that count. Reconnect the USB device and reopen capture after a USB suspend or disconnect. [CANExplorer interface documentation](https://akj7.github.io/CANExplorer/reference/interfaces/#socketcand)

The two-channel profile uses the Linux `gs_usb` ABI and requires `listen-only on` if using SocketCAN. The v6.12 driver supports up to three channels. Use the bridge for four. [Linux 6.12 gs_usb driver](https://github.com/torvalds/linux/blob/v6.12/drivers/net/can/usb/gs_usb.c)

## Verification status

The portable firmware core passed the receive-mode, USB-record and overflow tests for both profiles. CANExplorer’s live Socketcand source received 32 synthetic frames per channel in each profile. The test checks payload bytes, standard and extended IDs, classic and FD format, BRS and ESI, host timestamps, channel mapping and rejection of a Socketcand send command. Fixture code is under [tests](tests). The CANExplorer run used [commit `0c29cdc`](https://github.com/AKJ7/CANExplorer/commit/0c29cdc91417f1ba5cf38b6c561bdb5e4bd9ae1a) and python-can 4.6.1.

Physical USB enumeration, host current, receive-only electrical behavior, four-way harness and power integration, loss rate and sustained throughput are bench checks. [Four-channel bench acceptance](../../docs/four-channel-bench.md)
