# MOST media bus capture interface drawing

Revision **Interface**. Status **Interface drawing · target medium pending**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Identified MOST ring"]
    N1["Appropriate medium and certified capture point"]
    N2["Dedicated timing adapter"]
    N3["Offline record handling"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| Target MOST port | Optical or electrical variant identified first | See circuit and verification |
| Capture host | Qualified dedicated interface | See circuit and verification |

## Mechanical and electrical checks

- Manufacturer drawings, ring tap, component availability, keepout and decoder support remain unresolved.

The drawing defines signal flow and interface constraints. PCB routing and fabrication data are pending. The M0 mounting drawing remains the integration reference.

- [M0 mounting and service access](../../../mechanical/Modular-OBD-R06-Fit-Drawings.pdf)
