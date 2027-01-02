# Multi-CAN expansion · channels 3 and 4 interface drawing

Revision **R02**. Status **CAD verified · bench pending**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Two separate CAN field taps"]
    N1["Hardware-silent ADM3055E devices"]
    N2["Two MCP2518FD controllers"]
    N3["J8 SPI and per-channel select/interrupt"]
    N4["Computer capture through R06A"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
```

| Port | Role | Contacts |
| --- | --- | --- |
| J1 | Optional R06A J8 SPI host connection | 1 SCK, 2 MISO, 3 MOSI, 4 CAN3 CS_N, 5 CAN4 CS_N, 6 CAN3 IRQ_N, 7 CAN4 IRQ_N, 8 HOST_GND |
| J2 | Separate 3.3 V VIO from a qualified host source | See circuit and verification |
| J3 | Separate regulated 5 V from AUX5 | See circuit and verification |
| J4/J5 | Individually isolated CAN3/CAN4 field ports | 1 CAN_H, 2 CAN_L, 3 Isolated channel return |

## Mechanical and electrical checks

- R02 DRC/ERC/parity and CAD connectivity passed. The nominal adjacent AUX5-to-CAN34 copper spacing in the checked stack is 8.50 mm. Independent capture, hardware silence, boot backfeed and the cable bend are bench acceptance gates.

## KiCad drawings

- [Native PCB](../../../hardware/expansion/CAN34-R02/CAN34-R02.kicad_pcb)
- [Dimensioned front and back placement](pcb-placement.svg)
- [Schematic PDF](schematic.pdf)
- [Net, pad, route width, layer and via inventory](routed-nets.csv)
- [F.Cu copper](copper-f-cu.svg)
- [In1.Cu copper](copper-in1-cu.svg)
- [In2.Cu copper](copper-in2-cu.svg)
- [B.Cu copper](copper-b-cu.svg)

Each copper plot includes the board outline. The CSV uses native pad names and reports track lengths by layer. Length totals include branches and exclude vias and planes. These drawings describe the source PCB identified by the SHA-256 column.
