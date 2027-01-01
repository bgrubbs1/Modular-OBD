# Expansion engineering files

| Module | Native CAD and BOM | Current status |
| --- | --- | --- |
| AUX5-R01 | [KiCad project](AUX5-R01/AUX5-R01.kicad_pro) · [BOM](AUX5-R01/AUX5-R01-BOM.csv) · [STEP](../../mechanical/AUX5-R01-Populated.step) | Regulated 5 V input and current-limited distribution. KiCad 10.0.5 reports zero ERC errors, board rule violations, opens, and schematic parity mismatches. Power and fit bench checks are pending. |
| CAN34-R01 | [KiCad project](CAN34-R01/CAN34-R01.kicad_pro) · [BOM](CAN34-R01/CAN34-R01-BOM.csv) · [STEP](../../mechanical/CAN34-R01-Populated-Review.step) | Two isolated, hardware-silent CAN FD receive channels. KiCad 10.0.5 reports zero ERC errors, board rule violations, or parity mismatches and two unconnected items. |

CAN34-R01 still needs the CAN 4 converter-supply connection from U6.19 to C416.1 and the CAN 3 isolated return connection at U5.15. It uses the R06A J8 SPI and interrupt harness plus separate regulated 5 V and R06A-powered 3.3 V reference connections. The VIO pickup, assembled fit, and synchronized four-channel capture remain to be verified.

The R06 base quote contains only the R06A and R06B manufacturing files. [PCBWay quote package](../../manufacturing/README.md)
