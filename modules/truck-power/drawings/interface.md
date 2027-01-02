# Protected 12/24 V power layer interface drawing

Revision **Interface**. Status **Interface drawing · no routed PCB**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Vehicle or bench power source"]
    N1["Fuse, reverse-polarity and transient protection"]
    N2["Regulated or isolated 5 V converter"]
    N3["AUX5 protected distribution"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| Protected input | Future keyed power-only inlet, rating TBD | See circuit and verification |
| Regulated output | AUX5 5 V input after electrical qualification | See circuit and verification |

## Mechanical and electrical checks

- Board thickness, standoff length, converter part choice and conformance remain open. Require loaded thermal, transient, reverse polarity, short and brownout testing.

The drawing defines signal flow and interface constraints. PCB routing and fabrication data are pending. The M0 mounting drawing remains the integration reference.

- [M0 mounting and service access](../../../mechanical/Modular-OBD-R06-Fit-Drawings.pdf)
