# PCBWay prototype quote package

The quote covers the R06A carrier and R06B stacking companion. Fabricate **five of each** and assemble **one of each from that lot**. The lot yields one assembled pair and four spare bare pairs. PCBWay sources and installs every component in the factory BOM. The owner installs the Nuvoton M463SGCAE MCU in LQFP-64 at R06A U1 after delivery. R06A J8 remains unpopulated in the base build.

Use the [PCBWay prototype quote form](https://www.pcbway.com/orderonline.aspx) with this package and the settings below.

## Selected options

| Setting | R06A carrier | R06B stacking companion |
| --- | --- | --- |
| Board dimensions | 80.00 × 53.34 mm | 61.50 × 53.34 mm |
| Finished thickness | 1.60 mm | 1.60 mm |
| Copper layers | 4 | 2 |
| Material | FR-4 | FR-4 |
| Copper | 1 oz outer and inner | 1 oz outer |
| Finish | Lead-free HASL | Lead-free HASL |
| Solder mask and silkscreen | Green and white | Green and white |
| Minimum plated through drill in artwork | 0.20 mm | 0.30 mm |
| Via process | Standard plated through vias | Standard plated through vias |
| Track and space option | 5/5 mil class | Standard |
| Controlled impedance | 90 Ω differential target for top-layer USB. Confirm the stackup with the fabricator before production. | Standard stackup |
| Board delivery format | Single boards | Single boards |
| Fabricate / assemble | 5 / 1 | 5 / 1 |
| Component sourcing | PCBWay for the factory BOM | PCBWay for the factory BOM |
| SMT sides | Top and bottom | Top |
| Factory placement count | 88 SMT + 6 through-hole | 5 SMT + 4 through-hole |
| Unique factory MPNs | 42 | 7 |

The factory uses its own paste tooling for assembly. The quote requests no separate stencil. Request the itemized parts, labor, shipping, and duties or tax in PCBWay’s quote. The selections here are the requested configuration. A posted engineering approval and final price are pending.

## Upload these eight files

Use the fabrication ZIP in the Gerber field, the factory BOM in the BOM field, and the SMT centroid in the centroid field. Put the through-hole placement CSV in Assembly Other Files.

| PCBWay field | R06A | R06B |
| --- | --- | --- |
| Gerber, drill and paste ZIP | [R06A customer-install variant](R06A/M0-R06A-USB-CAN-U1-CUSTOMER-INSTALL-Gerbers.zip) | [R06B all-fitted variant](R06B/M0-R06B-STACK-ALL-FITTED-Gerbers.zip) |
| Factory BOM | [R06A factory BOM](R06A/R06A-Factory-BOM.csv) | [R06B factory BOM](R06B/R06B-Factory-BOM.csv) |
| SMT centroid | [R06A SMT positions](R06A/R06A-SMT-Centroid.csv) | [R06B SMT positions](R06B/R06B-SMT-Centroid.csv) |
| Assembly Other Files | [R06A through-hole positions](R06A/R06A-THT-Placement.csv) | [R06B through-hole positions](R06B/R06B-THT-Placement.csv) |

**R06A assembly notes.** Fit J1 from the bottom and J2 from the top. J9 is bottom-side SMT. Leave U1 and J8 empty. The selected R06A ZIP also omits the paste apertures for U1 and J8.

**R06B assembly notes.** Fit J3 through J6 from the bottom. All SMT parts are on top.

The complete design BOMs are [R06A including U1](../hardware/R06A/R06A-BOM.csv) and [R06B](../hardware/R06B/R06B-BOM.csv). The files labeled `BARE` are alternate copper-and-drill packages for a bare-board-only quote. [File integrity manifest](../SHA256SUMS.txt) · [PCBWay assembly file requirements](https://www.pcbway.com/assembly-file-requirements.html)
