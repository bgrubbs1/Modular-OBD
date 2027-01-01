# R06 fabrication and assembly

The base uses one R06A and one R06B. The prototype quote configuration is five fabricated units of each design, with one of each assembled from the five. This yields one prototype pair and four spare bare pairs. Supply, assembly, shipping, duties, and tax are separate quote items. [Selected PCBWay settings and upload checklist](../manufacturing/README.md)

| Detail | R06A | R06B |
| --- | --- | --- |
| Size | 80.00 × 53.34 mm | 61.50 × 53.34 mm |
| Finished PCB thickness | 1.60 mm | 1.60 mm |
| Copper layers | 4 | 2 |
| Smallest plated through drill | 0.20 mm | 0.30 mm |
| SMT sides in factory variant | Top and bottom | Top |
| Fitted SMT in factory variant | 88 | 5 |
| Fitted through-hole in factory variant | 6 | 4 |
| Fitted total in factory variant | 94 | 9 |

Each manufacturing folder contains a copper and drill archive for bare fabrication and a separate archive with paste for the factory assembly variant. Use one archive per board and select the variant for that quote. R06A's USB differential routing needs a manufacturer-reviewed impedance stackup. The project uses standard plated through vias. The current geometry check found no via drill in an SMT land.

## R06A USB/CAN carrier

- Install the ATTEND 226A-1202 J1962 plug at J1 from the bottom. J2 is top-side through-hole. J9 is the only bottom-side SMT part in the factory variant.
- U1 is the Nuvoton M463SGCAE in LQFP-64. The complete BOM includes it. The factory assembly BOM, placements, and paste files omit it for local installation.
- J8 is reserved and unpopulated in both builds. The factory paste files omit its apertures as well.
- J7 is the keyed second CAN field connector. Confirm its mate and the J1962 connector against their exact drawings before buying production quantities.

## R06B stacking companion

- Install UNO Q mating headers J3 through J6 from the bottom. All SMT parts are on top.
- The Hirose connector joins R06A and R06B. Four screw axes and sleeves set the board gap and retain the stack.
- The scope includes all nine fitted components on R06B.

The complete prototype has 104 fitted parts across the pair, including the locally fitted MCU. The factory variant requests 103 placements. Physical connector seating and stock require separate confirmation.
