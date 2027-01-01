# Mechanical CAD

The STEP files open in Fusion 360 and other STEP-compatible CAD tools. The editable schematic and PCB sources are the [R06A KiCad project](../hardware/R06A) and [R06B KiCad project](../hardware/R06B).

| File | Contents |
| --- | --- |
| [R06 standalone assembly](M0-R06-Standalone.step) | Both populated R06 boards with the J1962 plug, connector geometry, spacers, and screws |
| [R06 with UNO Q](M0-R06-UNO-Q-Mate.step) | Both populated R06 boards and the Arduino UNO Q mechanical reference in the mated position |
| [R06A KiCad board model](R06A-Native-Geometry.step) · [R06B KiCad board model](R06B-Native-Geometry.step) | Individual PCB and library geometry used in the fit study |
| [R06A substrate](R06A-substrate.step) · [R06B substrate](R06B-substrate.step) | Bare board outlines and drill geometry |
| [AUX5 populated preview](AUX5-R01-Populated.step) · [AUX5 substrate](AUX5-R01-substrate.step) | Engineering CAD for regulated 5 V distribution |
| [CAN 3/4 populated preview](CAN34-R01-Populated-Review.step) | Engineering fit model for the two-channel receive-only add-on |

The nominal R06 stack measures 99.25 × 53.34 × 25.61 mm standalone and 99.25 × 53.34 × 32.71 mm with the UNO Q, including the J1962 plug. The CAD fit uses a 3.60 mm board-face gap. The populated hardware fit and retention remain bench checks. [Fit measurements and verification](../docs/verification.md)

The with-UNO-Q assembly positions the simplified ABX00162 STEP geometry by Arduino SA. The Arduino geometry is attributed to Arduino SA under CC BY-SA 4.0. Its placement and neutral display color were changed for this fit study. [Original Arduino STEP files](https://docs.arduino.cc/resources/models/ABX00162-step.zip) · [CC BY-SA 4.0 terms](https://creativecommons.org/licenses/by-sa/4.0/)

The native board STEP files use KiCad library models where available. The CAN 3/4 STEP includes a 3.20 × 2.50 × 1.20 mm datasheet envelope for the Abracon ASE oscillator and an envelope for the field connector. [KiCad library terms](https://www.kicad.org/libraries/license/) · [Abracon ASE dimensions](https://abracon.com/parametric/oscillators/ASE-40.000MHZ-L-C-T)

[File integrity manifest](../SHA256SUMS.txt)
