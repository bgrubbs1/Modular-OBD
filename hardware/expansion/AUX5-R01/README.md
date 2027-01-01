# AUX5-R01 bench integration

AUX5 distributes an already regulated 5 V source to an add-on. It has no raw vehicle or USB VBUS connection to R06. LM66100 uses CE feedback from VOUT. TPS2553-1 limits and latches off on faults. The 27.4 kΩ limit resistor sets the nominal threshold below 1 A. Use the measured current limit for any final power budget.

| Connector | Contacts | Assignment |
| --- | --- | --- |
| J1 four-position GH | 1 and 2 | Regulated 5 V input |
| J1 | 3 and 4 | Return |
| J2 five-position GH | 1 and 2 | Current-limited 5 V output |
| J2 | 3 | Key position, no connection |
| J2 | 4 and 5 | Return |

The 61.50 × 53.34 × 1.60 mm board reuses the four R06 screw axes. Edge notches clear the R06A upper header courtyards by at least 0.285 mm nominally. This is a clearance of PCB footprint geometry. Verify seated connectors, tolerance, cable routing and spacers on populated hardware.

The CAD checks passed with zero ERC findings, rule violations, unconnected items, or schematic mismatches. Bench acceptance covers polarity, current limit, reverse feed, loaded voltage drop, and connector temperatures before load use. [LM66100 datasheet](https://www.ti.com/lit/ds/symlink/lm66100.pdf) · [TPS2553-1 datasheet](https://www.ti.com/lit/ds/symlink/tps2553-1.pdf)
[Populated review STEP](../../../mechanical/AUX5-R01-Populated.step)
