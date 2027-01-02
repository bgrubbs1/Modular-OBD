# SWCAN and fault-tolerant CAN receivers interface drawing

Revision **Interface**. Status **Interface drawing · no routed PCB**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Legacy CAN harness"]
    N1["Physical-layer-specific receiver"]
    N2["Isolated timestamped CAN capture"]
    N3["Offline frame decode"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| SWCAN | OEM-identified single-wire line | See circuit and verification |
| FT CAN | OEM-identified fault-tolerant differential pair | See circuit and verification |

## Mechanical and electrical checks

- Load, silent mode, physical-layer error modes and wake-state behavior are pending.

The drawing defines signal flow and interface constraints. PCB routing and fabrication data are pending. The M0 mounting drawing remains the integration reference.

- [M0 mounting and service access](../../../mechanical/Modular-OBD-R06-Fit-Drawings.pdf)
