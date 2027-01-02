# Polaris UTV field harness interface drawing

Revision **Interface**. Status **Interface drawing · exact vehicle identification pending**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Identified Polaris model and year"]
    N1["OEM connector drawing and keyed adapter"]
    N2["Isolated receive channel"]
    N3["Recorded vehicle traffic"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| Polaris OEM service connector | Unassigned until exact model and year | See circuit and verification |
| Isolated receiver | Select the verified field channel after OEM pin mapping | See circuit and verification |

## Mechanical and electrical checks

- Exact trim, year, connector manufacturer, mating drawing, compatible bus, which messages can be observed and enclosure strain relief remain open.

The drawing defines signal flow and interface constraints. PCB routing and fabrication data are pending. The M0 mounting drawing remains the integration reference.

- [M0 mounting and service access](../../../mechanical/Modular-OBD-R06-Fit-Drawings.pdf)
