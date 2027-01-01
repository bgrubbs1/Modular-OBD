# Mechanical CAD

| Assembly | Fusion 360 archive | STEP |
| --- | --- | --- |
| R06 standalone, including the J1962 plug and fasteners | [Fusion](Modular-OBD-R06-Standalone.f3d) | [STEP](M0-R06-Standalone.step) |
| R06 mated to the official Arduino UNO Q | [Fusion](Modular-OBD-R06-UNO-Q.f3d) | [STEP](M0-R06-UNO-Q-Mate.step) |
| R06 and UNO Q exploded along the stack axis | [Fusion](Modular-OBD-R06-UNO-Q-Exploded.f3d) | [STEP](Modular-OBD-R06-UNO-Q-Exploded.step) |

The nominal envelope including the J1962 plug is 99.25 × 53.34 × 25.61 mm standalone and 99.25 × 53.34 × 32.71 mm with the UNO Q. The 3.60 mm R06 board-face gap and connector seating were checked in CAD. The exploded view separates the boards and fasteners for inspection. Populated fit and retention still need a physical check. [Dimension and fit evidence](../docs/verification.md)

## Open the current version in Fusion

1. Download or clone this repository and keep the script and manifest together in [OpenLatestModularOBD](../tools/fusion/OpenLatestModularOBD).
2. In Fusion, open **Utilities → Scripts and Add-Ins** and add that folder as a script.
3. Run **Open Latest Modular OBD** and choose `mated`, `standalone`, or `exploded`.

The script resolves GitHub `main` to a specific commit, checks the chosen STEP against that commit’s SHA-256 manifest, and opens it as a new Fusion design. The design records the source URL, hash, and commit. Run the script again to refresh. Edit board placement and outlines in their native KiCad project before updating the exported assemblies.

## Individual boards

| Board | Models |
| --- | --- |
| R06A carrier | [KiCad model](R06A-Native-Geometry.step) · [Substrate](R06A-substrate.step) |
| R06B companion | [KiCad model](R06B-Native-Geometry.step) · [Substrate](R06B-substrate.step) |
| AUX5-R01 | [Populated STEP](AUX5-R01-Populated.step) · [Substrate](AUX5-R01-substrate.step) |
| CAN34-R02 | [Populated STEP](CAN34-R02-Populated.step) · [Substrate](CAN34-R02-Substrate.step) |

The UNO Q models and adapted views credit Arduino SA under CC BY-SA 4.0. The native board STEP files use KiCad library models where available. The CAN 3/4 STEP includes datasheet part envelopes for the Abracon ASE oscillator and the field connector. [Arduino STEP source](https://docs.arduino.cc/resources/models/ABX00162-step.zip) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · [KiCad library terms](https://www.kicad.org/libraries/license/) · [Abracon ASE dimensions](https://abracon.com/parametric/oscillators/ASE-40.000MHZ-L-C-T)
