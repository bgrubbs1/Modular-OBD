# Heavy-truck J1939 Type II cable interface drawing

Revision **R01**. Status **Drawing and wire list · OEM validation pending**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Vehicle Deutsch Type II"]
    N1["Keyed passive three-conductor harness"]
    N2["Compatible isolated CAN receiver"]
    N3["J1939 decoding from records"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| Type II J1939-13 connector | Verify against the exact chassis drawing | C Primary CAN_H, D Primary CAN_L, A Field return after OEM confirmation, B Unwired · battery feed, E Shield kept separate |
| Isolated CAN three-contact field port | Use one channel only | 1 CAN_H, 2 CAN_L, 3 Isolated channel return |

## Mechanical and electrical checks

- Confirm year/model and chassis wiring. Check cavity keying, end-to-end continuity, unused positions, shield disposition and no extra termination on a powered fixture.

- [Wire schedule](../../../hardware/expansion/Truck-Type2-R01/Truck-Type2-R01-Wires.csv)
