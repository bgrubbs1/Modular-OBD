# Auxiliary sensors and RF reception interface drawing

Revision **Interface**. Status **Interface drawing · sensor selection pending**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Optional sensor or receive antenna"]
    N1["Dedicated low-voltage interface"]
    N2["Timestamp alignment with CAN"]
    N3["Host correlation and storage"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| Sensor inlet | Per-sensor shrouded connector or receive antenna | See circuit and verification |
| Host | Recorded data interface, profile TBD | See circuit and verification |

## Mechanical and electrical checks

- Select a first sensor, accuracy, expected range and timestamp target before naming a circuit, footprint or mating height.

The drawing defines signal flow and interface constraints. PCB routing and fabrication data are pending. The M0 mounting drawing remains the integration reference.

- [M0 mounting and service access](../../../mechanical/Modular-OBD-R06-Fit-Drawings.pdf)
