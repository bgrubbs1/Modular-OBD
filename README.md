# Modular OBD

Modular OBD is a compact, two-board USB vehicle-data acquisition prototype. The R06A carrier has two isolated CAN FD channels and is designed for direct USB-C capture to a computer. The R06B companion mates with an optional Arduino UNO Q for local decoding, logging, and analysis.

![Standalone Modular OBD R06 prototype, showing the current boards and the J1962 plug](media/modular-obd-r06-standalone.png)

*CAD render of the R06 prototype submitted for quote.*

| Board | Purpose | PCB size | Copper layers |
| --- | --- | --- | --- |
| [R06A](hardware/R06A/M0-R06A-USB-CAN.kicad_pro) | Nuvoton M463SGCAE, USB-C, two isolated CAN FD channels, J1962 plug | 80.00 × 53.34 × 1.60 mm | 4 |
| [R06B](hardware/R06B/M0-R06B-STACK.kicad_pro) | Stack connector, UNO Q mating headers, isolated one-way log link | 61.50 × 53.34 × 1.60 mm | 2 |

Both boards passed KiCad electrical, routing, and schematic parity checks. Standalone USB capture, physical mating, and operation on a vehicle still need bench validation.

## Arduino UNO Q

| Mated assembly | Exploded assembly |
| --- | --- |
| ![R06A and R06B mated to the official Arduino UNO Q model](media/modular-obd-r06-mated.png) | ![Exploded view showing R06A, R06B, retaining hardware, and the optional Arduino UNO Q](media/modular-obd-r06-exploded.png) |

The modeled PCB face gap between R06A and R06B is **3.60 mm**. Including the J1962 plug, the stack measures **99.25 × 53.34 × 25.61 mm** standalone and **99.25 × 53.34 × 32.71 mm** with the UNO Q. Four aligned fasteners retain the boards and carry the spacer sleeves. The renders use the official Arduino UNO Q ABX00162 CAD geometry. [Fit measurements](docs/verification.md)

[Download Fusion and STEP assemblies](mechanical/README.md) · [Open the current GitHub CAD in Fusion](mechanical/README.md#open-the-current-version-in-fusion)

## Design and manufacturing

| Board | Complete parts list | Factory parts list |
| --- | --- | --- |
| [R06A KiCad](hardware/R06A) | [R06A BOM](hardware/R06A/R06A-BOM.csv) | [R06A factory BOM](manufacturing/R06A/R06A-Factory-BOM.csv) |
| [R06B KiCad](hardware/R06B) | [R06B BOM](hardware/R06B/R06B-BOM.csv) | [R06B factory BOM](manufacturing/R06B/R06B-Factory-BOM.csv) |

[PCBWay options, exact Gerbers, and placement files](manufacturing/README.md) · [Assembly notes](docs/assembly.md) · [SHA-256 manifest](SHA256SUMS.txt)

## Expansion

R06A reserves upper female header positions. R06B mates to the UNO Q beneath the base and carries an isolated, one-way UART log link. The UNO Q uses its own supply. Additional CAN channels use the optional J8 host connection and separate power. J8 is unpopulated in the R06 quote.

The expansion files track the regulated 5 V AUX board, isolated CAN channels 3 and 4, a heavy-duty J1939 harness, and light-truck and UTV interface requirements. [Expansion CAD, BOMs, and verification status](hardware/expansion/README.md)

## Credits

Modular OBD draws on the open-hardware Macchina M2 project by Macchina LLC. The R06 USB carrier, UNO Q stack, and expansion designs are specific to Modular OBD. [Macchina M2 source](https://github.com/macchina/m2-hardware) · [Macchina open hardware and licensing](https://docs.macchina.cc/product-documentation/m2-docs/detailed-reference/open-source/)

The assembly views use the official Arduino UNO Q STEP by Arduino SA. The UNO Q was repositioned and recolored for the assembled and exploded views. The adapted Arduino geometry and the views containing it are offered under CC BY-SA 4.0. [Arduino source](https://docs.arduino.cc/resources/models/ABX00162-step.zip) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
