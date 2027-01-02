# LIN and K-line receivers interface drawing

Revision **Interface**. Status **Interface drawing · no routed PCB**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Documented single-wire circuit"]
    N1["Protocol-specific high-impedance front end"]
    N2["Isolated serial capture"]
    N3["Offline LIN or K-line decoder"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| LIN | Dedicated OEM-documented LIN line and field return | See circuit and verification |
| K-line | Separate ISO 9141/14230 line and field return | See circuit and verification |

## Mechanical and electrical checks

- Resolve explicit power-off load, default mode behavior, actual line thresholds, fault survival, timestamping and receiver isolation before routing release.

The drawing defines signal flow and interface constraints. PCB routing and fabrication data are pending. The M0 mounting drawing remains the integration reference.

- [M0 mounting and service access](../../../mechanical/Modular-OBD-R06-Fit-Drawings.pdf)
