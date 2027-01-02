# UNO Q stack companion interface drawing

Revision **R06B**. Status **CAD verified · bench pending**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["M0 UART log source"]
    N1["One-way isolation barrier"]
    N2["R06B mating headers"]
    N3["USB-independent UNO Q processing"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
```

| Port | Role | Contacts |
| --- | --- | --- |
| J1 DF40 | R06A mate | 1 M0_LOG_TX, 2 HOST_GND, 3 +3V3_HOST, 4 HOST_GND |
| Arduino-side headers | Mechanically matched to official UNO Q design | See circuit and verification |
| UART | One-way isolated log path to the optional UNO Q | See circuit and verification |

## Mechanical and electrical checks

- PCB size 61.50 × 53.34 × 1.60 mm, two copper layers. CAD and track continuity verified. Verify connector engagement, electrical isolation, and receipt of logs with a populated UNO Q stack.

## KiCad drawings

- [Native PCB](../../../hardware/R06B/M0-R06B-STACK.kicad_pcb)
- [Dimensioned front and back placement](pcb-placement.svg)
- [Schematic PDF](schematic.pdf)
- [Net, pad, route width, layer and via inventory](routed-nets.csv)
- [F.Cu copper](copper-f-cu.svg)
- [B.Cu copper](copper-b-cu.svg)

Each copper plot includes the board outline. The CSV uses native pad names and reports track lengths by layer. Length totals include branches and exclude vias and planes. These drawings describe the source PCB identified by the SHA-256 column.
