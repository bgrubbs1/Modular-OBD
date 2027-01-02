# GrubBUS

<p align="center">
  <img src="media/grubbus-logo.jpg" width="384" height="216" alt="GrubBUS logo with a goggled grub holding a wrench and a USB plug">
</p>

GrubBUS is an open-source, stackable, listen-only vehicle-network capture prototype. The two-board M0 Base Block is designed to record up to two isolated Classical CAN or CAN FD channels over USB-C. The optional Arduino UNO Q is the planned headless logging host. **Live-vehicle testing is pending.**

Suggestions, new modules, and remixes are welcome. [Suggest an addition](https://github.com/bgrubbs1/Modular-OBD/issues) · [Fork to make your own version](https://github.com/bgrubbs1/Modular-OBD/fork) · [Contribute a change](https://github.com/bgrubbs1/Modular-OBD/pulls)

## Verified now

- **PCB designs.** The M0 base and four routed add-on or bench boards passed KiCad electrical, routing, and schematic parity checks. [Native KiCad reports](docs/evidence/kicad-recheck-20270101/README.md)
- **Capture software.** The software path delivered all 448 synthetic test frames to CANExplorer. USB Capture v0.2.0 includes Windows launchers, session loss reporting, and offline CSV and optional DBC analysis. [Windows release](https://github.com/bgrubbs1/Modular-OBD-Software/releases/tag/v0.2.0) · [R06 firmware](firmware/m0-r06/README.md) · [Software credits](https://github.com/bgrubbs1/Modular-OBD-Software/blob/v0.2.0/CREDITS.md)
- **Mechanical CAD.** The nominal fit model uses the official UNO Q geometry. [Fit measurements](docs/verification.md)

Bench qualification covers bus loading, termination, and behavior during startup, reset, and power loss. [Bench plan](docs/four-channel-bench.md)

## Milestone ladder

The populated-hardware milestones are pending.

1. **Two CAN channels over USB.** Populate M0 and match both USB receive streams to known frames on an isolated bench fixture.
2. **Four simultaneous CAN channels.** Add CAN34 and its qualified supplies. Verify all four isolated streams and measure timing and frame loss.
3. **Headless UNO Q logging.** Verify the one-way log link and confirm that the separately powered UNO Q can record without a tethered computer.
4. **Protocol blocks and power pancakes.** Qualify the J1850 and J1708 receivers and the vehicle-specific J1939 harness. Develop LIN/K-line and automotive Ethernet capture, and qualify the planned 18 V and 24 V power layers.

## M0 Base Block

![Standalone Modular OBD R06 prototype, showing the current boards and the J1962 plug](media/modular-obd-r06-standalone.png)

*CAD render of the quoted R06 design with its KiCad silkscreen.*

| Board | Purpose | PCB size | Copper layers |
| --- | --- | --- | --- |
| [R06A](hardware/R06A/M0-R06A-USB-CAN.kicad_pro) | Nuvoton M463SGCAE, USB-C, two isolated CAN FD channels, J1962 plug | 80.00 × 53.34 × 1.60 mm | 4 |
| [R06B](hardware/R06B/M0-R06B-STACK.kicad_pro) | Stack connector, UNO Q mating headers, isolated one-way log link | 61.50 × 53.34 × 1.60 mm | 2 |

[GrubBUS homepage and power guide](https://bgrubbs1.github.io/Modular-OBD/) · [System logic and setup](docs/module-logic.md) · [Module flowchart](https://bgrubbs1.github.io/Modular-OBD/modules/choose/)

## Arduino UNO Q

| Mated assembly | Exploded assembly |
| --- | --- |
| ![R06A and R06B mated to the official Arduino UNO Q model](media/modular-obd-r06-mated.png) | ![Exploded view showing R06A, R06B, retaining hardware, and the optional Arduino UNO Q](media/modular-obd-r06-exploded.png) |

The modeled PCB face gap between R06A and R06B is **3.60 mm**. Including the J1962 plug, the stack measures **99.25 × 53.34 × 25.61 mm** standalone and **99.25 × 53.34 × 32.71 mm** with the UNO Q. Four aligned fasteners retain the boards and carry the spacer sleeves. The models use the official Arduino ABX00162 STEP for mating geometry and Arduino’s Allegro layout for additional board detail. The renders show the top pad layout and visual outlines for small passive packages. [Fit measurements](docs/verification.md)

[Fusion and STEP assemblies](mechanical/README.md) · [Dimensioned drawings](mechanical/Modular-OBD-R06-Fit-Drawings.pdf) · [Component model sources](mechanical/Component-Model-Sources.md) · [Open current CAD in Fusion](mechanical/README.md#open-the-current-version-in-fusion)

## Design and manufacturing

| Board | Complete parts list | Factory parts list |
| --- | --- | --- |
| [R06A KiCad](hardware/R06A) | [R06A BOM](hardware/R06A/R06A-BOM.csv) | [R06A factory BOM](manufacturing/R06A/R06A-Factory-BOM.csv) |
| [R06B KiCad](hardware/R06B) | [R06B BOM](hardware/R06B/R06B-BOM.csv) | [R06B factory BOM](manufacturing/R06B/R06B-Factory-BOM.csv) |

The original hardware is released under CERN-OHL-P-2.0. The original firmware and capture tools use MIT. [Open-source licenses](LICENSE.md)

Use the GrubBUS manufacturing package for the exact Gerbers, drill files, BOMs, placement files, and PCBWay settings for the M0 base. [Manufacturing package](manufacturing/README.md) · [PCBWay prototype quote](https://www.pcbway.com/orderonline.aspx) · [Assembly notes](docs/assembly.md) · [SHA-256 manifest](SHA256SUMS.txt)

## How the blocks stack

The M0 Base Block is one of five planned block families. The others cover extra CAN, light-truck and legacy buses, heavy trucks, and professional or specialty interfaces. A sixth family stays in reserve. The optional 18 V and 24 V power pancakes are separate power options. The gallery indexes individual board designs, harnesses, and future interfaces. [Physical roadmap](https://bgrubbs1.github.io/Modular-OBD/#the-physical-roadmap)

- **M0 by itself** · R06A and R06B make up the base assembly. R06A's USB-C is the computer connection for capture. The UNO Q is optional.
- **UNO Q below the base** · R06B mates to the official UNO Q connector geometry and carries an isolated, one-way log link. The UNO Q uses its own power for local logging, decoding and analysis.
- **Application layers above the base** · Keep the four shared screw axes and put spacers on those screws. A layer may share the mechanical stack while using its own keyed cable or power feed. The reserved upper headers do not establish a universal electrical pass-through.
- **Four independent CAN channels** · R06A provides CAN 1/2. [CAN34-R02](modules/can34/README.md) adds CAN 3/4. It uses the optional J8 SPI connection, a separate 3.3 V host reference, and regulated 5 V from [AUX5](modules/aux5/README.md). J8 is unpopulated in the current PCBWay base quote. [Four-channel bench plan](docs/four-channel-bench.md)
- **Truck and UTV profiles** · [J1939 Type II](modules/truck-j1939/README.md) reuses an isolated CAN channel. [24 V power](modules/truck-power/README.md), [J1708](modules/j1708/README.md), [Ranger J1850 PWM](modules/legacy-j1850/README.md), and the [Polaris harness](modules/utv/README.md) have separate engineering evidence and acceptance checks.

The nominal CAD stack with R06, UNO Q, AUX5, and CAN34 is **49.14 mm high**, including the plug. [Fusion fit assembly](mechanical/Modular-OBD-R06-Expansion-Fit.f3d) · [STEP fit assembly](mechanical/Modular-OBD-R06-Expansion-Fit.step)

CAN34-R02, AUX5-R01, J1850-RX-R01, and J1708-RX-R01 all passed the KiCad recheck. The J1850 and J1708 boards are receive fixtures. The J1939 Type II harness has a drawing and wire list. The Polaris harness and protected 12/24 V power layer remain at interface design. [Expansion results](docs/evidence/kicad-recheck-20270101/README.md#routed-expansions)

[Choose a configuration and view the flowchart](docs/choose-a-module.md) · [All 16 modules, drawings, and Git branches](modules/README.md) · [Local plugins and skills](docs/module-development.md) · [Engineering references](docs/implementation-references.md)

## Credits

Modular OBD draws on the open-hardware Macchina M2 project by Macchina LLC. The R06 USB carrier, UNO Q stack, and expansion designs are specific to Modular OBD. [Macchina M2 source](https://github.com/macchina/m2-hardware) · [Macchina open hardware and licensing](https://docs.macchina.cc/product-documentation/m2-docs/detailed-reference/open-source/)

The assembly views use the official Arduino UNO Q STEP and Allegro layout by Arduino SA. The UNO Q artwork, placement, and colors were adapted for these views under CC BY-SA 4.0. [Arduino hardware source](https://docs.arduino.cc/hardware/uno-q/) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
