# Automotive Ethernet capture interface drawing

Revision **Interface**. Status **Interface drawing · no routed PCB**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Identified T1S / 100BASE-T1 / 1000BASE-T1 segment"]
    N1["Suitable tap or mirrored port"]
    N2["Timestamped packet capture"]
    N3["Host protocol analysis"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| Target Ethernet MDI | Physical connector and profile determined by target | See circuit and verification |
| Capture host | Bandwidth appropriate to the selected physical link | See circuit and verification |

## Mechanical and electrical checks

- Pending exact speed/profile, topology, qualification, capture bandwidth, PHY sleep states, plant drawing and physical fit.

The drawing defines signal flow and interface constraints. PCB routing and fabrication data are pending. The M0 mounting drawing remains the integration reference.

- [M0 mounting and service access](../../../mechanical/Modular-OBD-R06-Fit-Drawings.pdf)
