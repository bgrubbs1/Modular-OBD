# Mechanical CAD

| Assembly | Fusion 360 | STEP |
| --- | --- | --- |
| R06 standalone | [Fusion](Modular-OBD-R06-Standalone-Detail.f3d) | [STEP](Modular-OBD-R06-Standalone-Detail.step) |
| R06 mated to the Arduino UNO Q | [Fusion](Modular-OBD-R06-UNO-Q-Mated-Detail.f3d) | [STEP](Modular-OBD-R06-UNO-Q-Mated-Detail.step) |
| R06 and UNO Q exploded | [Fusion](Modular-OBD-R06-UNO-Q-Exploded-Detail.f3d) | [STEP](Modular-OBD-R06-UNO-Q-Exploded-Detail.step) |

[Dimensioned PDF](Modular-OBD-R06-Fit-Drawings.pdf) · [Standalone 1:1 DXF](M0-R06-Standalone-Orthographic.dxf) · [Mated 1:1 DXF](M0-R06-UNO-Q-Mate-Orthographic.dxf) · [Component model sources](Component-Model-Sources.md)

The detailed assemblies add silkscreen from the R06 KiCad layouts and from Arduino’s official 20261103 UNO Q Allegro layout. Arduino’s STEP controls the physical UNO Q dimensions and mate. The standalone assembly preserves 255 mechanical solids. The mated and exploded assemblies each preserve 387 mechanical solids. [Detail source counts and hashes](../docs/evidence/R06-Detailed-CAD-Audit.json)

The plug-inclusive envelope is **99.25 × 53.34 × 25.61 mm** standalone and **99.25 × 53.34 × 32.71 mm** with the UNO Q. The 3.60 mm R06 board-face gap and connector seating were checked in CAD. Populated fit and retention still need a physical check. [Mechanical verification data](../docs/verification.md)

## Open the current version in Fusion

1. Download or clone the repository and keep the script and manifest together in [OpenLatestModularOBD](../tools/fusion/OpenLatestModularOBD).
2. In Fusion, open **Utilities → Scripts and Add-Ins** and add that folder as a script.
3. Run **Open Latest Modular OBD**. Choose `mated`, `standalone`, `exploded`, `expansion`, `j1850`, or `j1708`.

The script resolves GitHub `main` to a commit, verifies that commit’s [model index](fusion-models.json) and the selected STEP against the SHA-256 manifest, and opens a new Fusion design. It records the source URL, hash, and commit. Select **Open Latest Modular OBD** again to pick up a published revision. Maintainers update the model index when releasing a new assembly.

## Expansion stack and individual boards

The nominal [R06 + UNO Q + AUX5-R01 + CAN34-R02 fit model](Modular-OBD-R06-Expansion-Fit.step) ([Fusion](Modular-OBD-R06-Expansion-Fit.f3d)) measures **99.25 × 53.34 × 49.14 mm** including the vehicle plug. The add-ons use four common mounting axes and 9.00 mm and 8.50 mm PCB face gaps. The latter leaves at least 8.50 mm from AUX5 board copper to CAN34 isolated board copper. Check fitted connectors, cables, and fastener engagement on a populated stack. [Mechanical fit](../docs/evidence/R06-Expansion-Fit.json) · [Interboard copper check](../docs/evidence/R06-Expansion-Copper-Fit.json)

| Board | Models |
| --- | --- |
| R06A carrier | [PCB STEP](R06A-Native-Geometry.step) · [Substrate](R06A-substrate.step) |
| R06B companion | [PCB STEP](R06B-Native-Geometry.step) · [Substrate](R06B-substrate.step) |
| AUX5-R01 | [Populated STEP](AUX5-R01-Populated.step) · [Substrate](AUX5-R01-substrate.step) |
| CAN34-R02 | [Populated STEP](CAN34-R02-Populated.step) · [Substrate](CAN34-R02-Substrate.step) |
| J1850-RX-R01 bench fixture | [Native Fusion](J1850-RX-R01-Fixture.f3d) · [Populated STEP](J1850-RX-R01-Populated.step) |
| J1708-RX-R01 bench fixture | [Native Fusion](J1708-RX-R01-Fixture.f3d) · [Populated STEP](J1708-RX-R01-Populated.step) |

The bench fixture models use the KiCad footprints and manufacturer package dimensions. Each STEP measures 61.50 × 53.34 × 5.84 mm. They are individual board models. Physical stacking, enclosure cutouts and cable clearances remain to be checked. [J1850 fixture](../modules/legacy-j1850/README.md) · [J1708 fixture](../modules/j1708/README.md)

The UNO Q mechanical geometry and artwork credit Arduino SA under CC BY-SA 4.0. Their colors and assembly positions were adapted for these views. [Arduino STEP and PCB source](https://docs.arduino.cc/hardware/uno-q/) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)