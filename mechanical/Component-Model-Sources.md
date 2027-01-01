# Component model sources

This register tracks the mechanical sources for R06A, R06B, AUX5-R01, and CAN34-R02. Component ordering data is in each board’s [BOM](../README.md#design-and-manufacturing) or [expansion package](../hardware/expansion/README.md). The [fit evidence](../docs/verification.md) records the nominal mating and access dimensions.

| Part and references | Geometry in the assembly | Manufacturer reference |
| --- | --- | --- |
| Arduino UNO Q ABX00162 | Original Arduino mechanical STEP for the board, mounting holes, and connector bodies. Detailed views overlay top silkscreen exported from Arduino’s Allegro board. | [Arduino STEP ZIP](https://docs.arduino.cc/resources/models/ABX00162-step.zip) · [Arduino hardware downloads](https://docs.arduino.cc/hardware/uno-q/) · [Dimensioned datasheet](https://docs.arduino.cc/resources/datasheets/ABX00162-datasheet.pdf) |
| ATTEND 226A-1202, R06A J1 | Vendor STEP for the J1962 housing and contacts, oriented on the current R06A footprint. | [ATTEND drawing and 3D download](https://www.attend.com.tw/en/product.php?act=view&id=11) |
| GCT USB4085-GF-A, R06A J2 | KiCad’s part-specific STEP. GCT specifies a 3.46 mm profile and 9.17 mm body length. The fit drawing uses the R06 USB-C cable approach gauge. | [GCT drawing and 3D configurator](https://gct.co/connector/usb4085) |
| Hirose DF40HC(3.5)-20DS-0.4V(51) and DF40C-20DP-0.4V(51), R06A J9 and R06B J1 | Both vendor STEP models. The measured assembly uses a nominal 3.60 mm PCB face gap. | [Receptacle](https://www.hirose.com/en/product/p/CL0684-4188-0-51) · [Plug](https://www.hirose.com/en/product/p/CL0684-4010-9-51) |
| Samtec SSW-110/108/106-01-G-S and TSW-110/108/106-07-G-S, R06A and R06B J3–J6 | Drawing-based housing and pin solids on 2.54 mm pitch. A supplier STEP should be used when an exact variant is available for review. | [SSW socket drawing](https://www.samtec.com/products/ssw-110-01-g-s) · [TSW header drawing](https://www.samtec.com/products/tsw-110-07-g-s) |
| JST GH horizontal headers, R06A, AUX5 and CAN34 | KiCad library models for the selected contact counts. The JST drawings define the mating plugs, retention and cable exit. | [JST GH drawing](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf) |
| Nuvoton M463SGCAE, R06A U1 | KiCad LQFP-64, 7 × 7 mm body, 0.40 mm pitch. The fully populated view includes this owner-installed part. | [Nuvoton M463](https://www.nuvoton.com/products/microcontrollers/arm-cortex-m4-mcus/m463-can-fd-usb-hs-series/m463sgcae/?tab=1) |
| Analog Devices ADM3055EBRIZ, R06A U4/U6 and CAN34 U5/U6 | Drawing-based RI-20 package envelope. | [ADM3055E package drawing](https://www.analog.com/media/en/technical-documentation/data-sheets/adm3055e-adm3057e.pdf) |
| TI TPS63061DSCR and TUSB320LAIRWBR, R06A U5 and U7 | Drawing-based maximum-package envelopes. The CAD uses 3.40 × 3.40 × 1.05 mm and 1.90 × 1.90 × 0.65 mm respectively. | [TPS63061](https://www.ti.com/lit/ds/symlink/tps63061.pdf) · [TUSB320LAI](https://www.ti.com/lit/ds/symlink/tusb320lai.pdf) |
| Abracon ASE-40.000MHZ-L-C-T, CAN34 Y1 | Drawing-based 3.20 × 2.50 × 1.20 mm package envelope. | [Abracon ASE](https://abracon.com/parametric/oscillators/ASE-40.000MHZ-L-C-T) |
| Remaining passive and surface-mount packages | Footprint-associated KiCad models where available. | [KiCad package model library](https://www.kicad.org/libraries/) · [Library licensing](https://www.kicad.org/libraries/license/) |

Three UNO Q mounting centers and the board outline registered the artwork to the STEP. The fourth mounting center in the Allegro layout differs from the STEP reference by 0.25 mm in X in the assembled orientation. The STEP controls the mechanical holes and the mating checks. Use the supplied [dimensioned CAD drawings](Modular-OBD-R06-Fit-Drawings.pdf) for nominal enclosure review and confirm the actual board before finalizing retention.

The mated and exploded render overlays use the Arduino top-side pads at their published positions. Small omitted packages use footprint-based visual envelopes. The dimensional files use the STEP solids and original mounting geometry. [Render detail counts](../docs/evidence/UNO-Q-Render-Detail.json)

## Update order

Update the KiCad PCB, schematic and parts data together. Check the current placement against the source drawings before regenerating the populated STEP. Re-export the relevant fabrication and placement files when the PCB revision changes. Regenerate the drawings and views from those same input revisions and publish them in the same GitHub update. The [Fusion refresh script](README.md#open-the-current-version-in-fusion) resolves the published model from the same commit as its [SHA-256 manifest](../SHA256SUMS.txt).