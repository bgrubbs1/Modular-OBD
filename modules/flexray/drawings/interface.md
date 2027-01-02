# FlexRay capture interface drawing

Revision **Interface**. Status **Interface drawing · no routed PCB**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["FlexRay A or B"]
    N1["Dedicated PHY and controller"]
    N2["Timestamped frame transport"]
    N3["Offline analyzer"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| FlexRay A or B | Independent target-specific field port | See circuit and verification |
| Capture host | Timing and data link to be qualified | See circuit and verification |

## Mechanical and electrical checks

- Target topology, qualified parts, timing acceptance and software capture remain pending.

The drawing defines signal flow and interface constraints. PCB routing and fabrication data are pending. The M0 mounting drawing remains the integration reference.

- [M0 mounting and service access](../../../mechanical/Modular-OBD-R06-Fit-Drawings.pdf)
