# CAN XL capture interface drawing

Revision **Interface**. Status **Interface drawing · no routed PCB**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["CAN XL segment"]
    N1["XL-rated controller and PHY"]
    N2["Host capture interface"]
    N3["Recorded frame inspection"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| CAN XL target port | Independent qualified physical link | See circuit and verification |
| Capture uplink | Controller and driver dependency | See circuit and verification |

## Mechanical and electrical checks

- Exact controller, RX sample logging, PHY interoperability, thermal support, capture throughput and software support are unresolved.

The drawing defines signal flow and interface constraints. PCB routing and fabrication data are pending. The M0 mounting drawing remains the integration reference.

- [M0 mounting and service access](../../../mechanical/Modular-OBD-R06-Fit-Drawings.pdf)
