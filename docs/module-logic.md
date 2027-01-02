# System logic and setup

Start with the Windows sample capture below. It exercises the logging and analysis workflow without hardware. For a populated prototype, use an isolated synthetic bus fixture and follow the board's bench checks before connecting it to another system.

## Signal flow

```mermaid
flowchart TB
    IN["CAN 1 and 2 fixture inputs"] --> M0["R06A · M0 USB CAN base"]
    MORE["CAN 3 and 4 fixture inputs"] --> CAN34["CAN34 · two extra receivers"]
    CAN34 -->|"J8 SPI and IRQ"| M0
    M0 -->|"USB-C data"| PC["Computer · CANExplorer or file recorder"]
    M0 -.->|"J9 log output"| STACK["R06B · optional companion"]
    STACK -.-> Q["UNO Q · local logging"]
```

R06A handles USB capture directly. CAN34 adds two channels to that same USB device once its host link and supplies are qualified. The R06B route to the UNO Q is a separate one-way log path with its own bench check.

## Power flow

```mermaid
flowchart TB
    USB["Computer USB supply"] --> BASE["R06A"]
    VIO["Qualified 3.3 V host reference"] -->|"J2"| EXP["CAN34"]
    REG["Regulated 5 V supply"] --> AUX["AUX5 distribution"]
    AUX -->|"J3 on CAN34"| EXP
    OWN["Independent UNO Q supply"] --> UNO["UNO Q"]
```

AUX5 distributes regulated 5 V. The proposed truck power board would supply regulated power upstream. Check the CAN34 rail limits, sequencing, and backfeed on the fixture before connecting the expansion. [Four-channel bench plan](four-channel-bench.md)

## Choose a capture setup

| Capture | Hardware path | Software path |
| --- | --- | --- |
| Try the workflow today | Computer only | Import the sample or run the Windows offline analyzer below |
| One or two CAN buses | R06A/R06B base with R06A connected by USB-C | Use the qualified base image and the one- or two-channel Windows launcher |
| Four CAN buses | Base plus CAN34, J8 link, separate VIO and regulated 5 V | Use the qualified expansion image and four-channel Windows launcher |
| Local logging with UNO Q | M0 base stacked on the UNO Q through R06B | Verify the one-way host link and UNO Q ingest independently |
| Legacy or vehicle-specific interface | Use the matching harness, dedicated bench receiver, or planned interface below | Follow the module's own capture and verification steps |

For a live fixture stream, start the matching capture launcher. In CANExplorer, add a Socketcand connection to `127.0.0.1` port `29536` for each channel you need. Match the fixture's mode and bit timing. [Windows capture and connection setup](https://github.com/bgrubbs1/Modular-OBD-Software/blob/v0.2.0/install/windows/README.md)

## Run the offline example

1. Download [the Windows capture tools](https://github.com/bgrubbs1/Modular-OBD-Software/releases/tag/v0.2.0), extract the ZIP and run `Install.cmd` with Python 3.10 or later available.
2. Put [the synthetic sample log](fixtures/modular-obd-example.log) in the extracted folder. Open PowerShell in that directory and run:

    ```powershell
    .\Analyze-Log.cmd .\modular-obd-example.log --csv .\example-frames.csv
    ```

3. Expect eight frames, two per channel on `can0` through `can3`, split evenly between Classical CAN and CAN FD. You can also open the `.log` in CANExplorer for offline inspection without installing the Windows bridge. The frame IDs and data in the sample are synthetic. [CANExplorer log formats](https://akj7.github.io/CANExplorer/reference/file-formats/)

## Instructions for each module

Each guide links to the module's drawings and identifies the check that must pass before it can be used in a stack. Six PCBs have matching KiCad reports. Populated USB capture and physical stack testing are pending. [KiCad evidence](evidence/kicad-recheck-20270101/README.md)

| Module | Use |
| --- | --- |
| [M0 USB/CAN base](../modules/r06a/USE.md) | Capture CAN 1 and 2 on a computer over USB-C |
| [UNO Q stack companion](../modules/r06b/USE.md) | Add an independently powered local log host |
| [CAN34](../modules/can34/USE.md) | Add isolated CAN 3 and 4 to the M0 USB stream |
| [AUX5](../modules/aux5/USE.md) | Distribute regulated 5 V to an expansion |
| [J1939 Type II harness](../modules/truck-j1939/USE.md) | Connect a confirmed truck CAN pair to an isolated field port |
| [Protected truck power](../modules/truck-power/USE.md) | Plan a protected regulated 5 V source for 12/24 V systems |
| [J1708/J1587](../modules/j1708/USE.md) | Capture legacy truck receiver output on a bench recorder |
| [J1850 PWM/VPW](../modules/legacy-j1850/USE.md) | Record legacy pulse timing on a bench recorder |
| [LIN/K-line](../modules/legacy-single-wire/USE.md) | Select a receive interface for the identified single-wire bus |
| [SWCAN/fault-tolerant CAN](../modules/legacy-can/USE.md) | Select a receiver matched to the legacy CAN physical layer |
| [Polaris UTV](../modules/utv/USE.md) | Match a harness to the documented model, year, and connector |
| [Automotive Ethernet](../modules/automotive-ethernet/USE.md) | Plan capture using a compatible TAP or mirror port |
| [CAN XL](../modules/can-xl/USE.md) | Plan capture with a CAN XL controller and physical layer |
| [FlexRay](../modules/flexray/USE.md) | Plan synchronized observation of channels A and B |
| [MOST](../modules/most/USE.md) | Select capture equipment for the exact optical or electrical network |
| [Sensors and RF](../modules/sensors/USE.md) | Plan timestamped auxiliary inputs and reception |
