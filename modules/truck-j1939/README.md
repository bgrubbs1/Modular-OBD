# Heavy-truck J1939 Type II cable

**R01** · Harness · Drawing and wire list · OEM validation pending

Uses an existing isolated CAN receiver with the OEM-documented Deutsch diagnostic connector and primary J1939 pair.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-truck-j1939/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/truck-j1939/modules/truck-j1939)

## Circuit and routing

The primary bus uses cavities C and D on the documented Type II assignment. The harness does not pick up battery at cavity B. It never ties cable shield into the receiver ground by assumption. Spare cavities stay unwired until separately identified with the OEM diagram.

A green Type II shell allows 500 kbit/s use. Verify the actual segment and bit rate by the chassis documentation. J1939 can use Classical CAN extended IDs, while J1939-22 requires an independently verified CAN FD bus. Secondary pairs and J1708 are separate interfaces.

## Verification

- Confirm year/model and chassis wiring. Check cavity keying, end-to-end continuity, unused positions, shield disposition and no extra termination on a powered fixture.

## Design files

- [Harness BOM](../../hardware/expansion/Truck-Type2-R01/Truck-Type2-R01-BOM.csv)
- [Wire schedule](../../hardware/expansion/Truck-Type2-R01/Truck-Type2-R01-Wires.csv)
- [Assembly and pin evidence](../../hardware/expansion/Truck-Type2-R01/README.md)
