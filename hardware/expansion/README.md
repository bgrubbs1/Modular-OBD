# Expansion engineering files

| Module | Native design and BOM | CAD and prototype manufacturing |
| --- | --- | --- |
| AUX5-R01, regulated 5 V distribution | [KiCad](AUX5-R01/AUX5-R01.kicad_pro) · [BOM](AUX5-R01/AUX5-R01-BOM.csv) · [Circuit and pinout](AUX5-R01/README.md) | [Populated STEP](../../mechanical/AUX5-R01-Populated.step) · [Gerbers and drill](../../manufacturing/AUX5-R01/AUX5-R01-Prototype-Gerbers.zip) · [Placement](../../manufacturing/AUX5-R01/AUX5-R01-Placement.csv) |
| CAN34-R02, two additional isolated CAN FD receive channels | [KiCad](CAN34-R02/CAN34-R02.kicad_pro) · [BOM](CAN34-R02/CAN34-R02-BOM.csv) · [Circuit and integration](CAN34-R02/README.md) | [Populated STEP](../../mechanical/CAN34-R02-Populated.step) · [Gerbers and drill](../../manufacturing/CAN34-R02/CAN34-R02-Prototype-Gerbers.zip) · [Placement](../../manufacturing/CAN34-R02/CAN34-R02-Placement.csv) |
| J1939 Type II primary CAN harness | [Harness BOM](Truck-Type2-R01/Truck-Type2-R01-BOM.csv) · [Wire list](Truck-Type2-R01/Truck-Type2-R01-Wires.csv) | [Assembly and continuity checks](Truck-Type2-R01/README.md) |

AUX5-R01 and CAN34-R02 pass KiCad ERC, DRC, connectivity, and schematic parity. The AUX5 input is already-regulated 5 V. The CAN34 integration also needs the separate host VIO feed and J8 connector. Test USB capture, the power budget, the harnesses, and the fitted stack on a bench before relying on these add-ons.

The J1850 PWM/VPW and J1708 receive fixtures have [routed native CAD, parts lists, and Fusion files](../../modules/README.md). Both passed KiCad ERC, DRC, open and parity checks. The Polaris model, year, and connector are still unknown. [Vehicle interfaces](Vehicle-Interfaces.md) · [CANExplorer capability coverage](CANExplorer-Coverage.md) · [R06A J8 signal map](R06A-J8.csv)

The 2027-01-01 recheck includes native ERC and DRC reports for all four routed expansions. All four boards returned zero findings, opens, and parity mismatches with the additional checks enabled. [KiCad recheck and input hashes](../../docs/evidence/kicad-recheck-20270101/README.md#routed-expansions)

PCBWay quote files for the base are in the R06A and R06B folders. [R06 quote package](../../manufacturing/README.md)
