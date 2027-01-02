# AUX5 regulated 5 V distribution interface drawing

Revision **R01**. Status **CAD verified · bench pending**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Regulated 5 V only"]
    N1["LM66100 reverse-current blocking"]
    N2["TPS2553-1 latching current limiter"]
    N3["Protected feed for add-ons"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| J1 | Regulated 5 V input | 1 +5V, 2 +5V, 3 GND, 4 GND |
| J2 | Current-limited output | 1 +5V_OUT, 2 +5V_OUT, 3 Key / NC, 4 GND, 5 GND |

## Mechanical and electrical checks

- ERC/DRC/connectivity/parity passed. Current limit, recovery after a fault, two-channel load, thermal margin and shutdown backfeed remain physical checks.

## KiCad drawings

- [Native PCB](../../../hardware/expansion/AUX5-R01/AUX5-R01.kicad_pcb)
- [Dimensioned front and back placement](pcb-placement.svg)
- [Schematic PDF](schematic.pdf)
- [Net, pad, route width, layer and via inventory](routed-nets.csv)
- [F.Cu copper](copper-f-cu.svg)
- [B.Cu copper](copper-b-cu.svg)

Each copper plot includes the board outline. The CSV uses native pad names and reports track lengths by layer. Length totals include branches and exclude vias and planes. These drawings describe the source PCB identified by the SHA-256 column.
