# Heavy-duty J1939 Type II harness R01

This passive harness connects the primary J1939 CAN pair and its field reference to an isolated three-position CAN port. It can use the R06A J7 field port or a verified CAN34 field port. The design uses three conductors. The vehicle battery, second CAN pair, shield and J1708 conductors remain open. The harness has no termination resistor.

| DEUTSCH Type II cavity | JST GH position | Function |
| --- | ---: | --- |
| C | 1 | CAN high |
| D | 2 | CAN low |
| A | 3 | Isolated field return, when the OEM drawing confirms A as the vehicle diagnostic return |

Build to the cavity letters molded into the housing. A drawing of a receptacle viewed from the mating face is mirrored when read as the harness plug. The 300 mm bench length is measured connector to connector. Keep C and D twisted into the terminations. Use the specified wire size and insulation diameter for each crimp and secure the wire transitions within strain relief.

Check continuity on the three specified paths and ensure all three are isolated from the empty cavities before connecting a fixture. Verify A, C and D against the exact vehicle service diagram before selecting a vehicle harness. J1708/J1587 needs a separate receiver.

[Wire schedule](Truck-Type2-R01-Wires.csv) · [Harness BOM](Truck-Type2-R01-BOM.csv) · [PEAK Type II CAN assignments](https://www.peak-system.com/products/accessories/cables/pcan-cable-j1939/) · [Example OEM diagnostic return assignment](https://www.cummins.com/sites/default/files/2019-02/A042J121.pdf)
