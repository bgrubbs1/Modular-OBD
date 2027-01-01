# CAN 3 and 4 receive expansion R02

The 80.00 × 53.34 mm four-layer board adds two isolated CAN FD receive channels. Each ADM3055E is held in silent mode in hardware and each controller TXCAN pin is disconnected. R02 preserves the R01 schematic connectivity, placement and 52-component BOM. It closes the U6 converter supply and U5 isolated return with standard through vias.

| Connector | Function |
| --- | --- |
| J1 | Eight-position SPI and interrupt harness for the optional R06A J8 footprint |
| J2 | Host-powered 3.3 V VIO reference and ground |
| J3 | Regulated 5 V load input from AUX5 |
| J4, J5 | CAN high, CAN low, and the respective isolated field return |

J8 ships unpopulated on the R06 base. Its eight contacts carry signals and ground. The separate VIO input requires a confirmed 3.3 V source and power-up sequencing. The separate 5 V input supplies the board. Check all four channels concurrently on a synthetic CAN fixture after integration.

KiCad 10.0.5 returned zero ERC findings, board violations, open connections, and parity mismatches after refill. The projected host/CAN3/CAN4 copper check found no pair at or below 8.30 mm. [BOM](CAN34-R02-BOM.csv) · [Electrical evidence](../../../docs/evidence/CAN34-R02-DRC.json) · [Projected copper check](../../../docs/evidence/CAN34-R02-Projected-Copper.txt)
