# M0 USB CAN base interface drawing

Revision **R06A**. Status **CAD verified · bench pending**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Two isolated CAN buses"]
    N1["ADM3055E devices"]
    N2["M463SGCAE controllers"]
    N3["R06A USB-C"]
    N4["Computer recording"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
```

| Port | Role | Contacts |
| --- | --- | --- |
| J2 USB-C | Computer USB data and base supply | See circuit and verification |
| J1 J1962 | CAN1 vehicle-side connector, host powered from USB | 5 CAN1 isolated return, 6 OBD_CAN_H, 14 OBD_CAN_L, 16 NC |
| J7 | CAN2 isolated three-contact field connector | 1 CAN2_H, 2 CAN2_L, 3 CAN2 isolated return |
| J8 | Optional expansion host port · DNP in PCBWay quote | 1 SCK, 2 MISO, 3 MOSI, 4 CAN3 CS_N, 5 CAN4 CS_N, 6 CAN3 IRQ_N, 7 CAN4 IRQ_N, 8 HOST_GND |
| J9 | DF40 M0-to-R06B log and reference link | 1 M0_LOG_TX, 2 HOST_GND, 3 +3V3_HOST, 4 HOST_GND |

## Mechanical and electrical checks

- PCB size 80.00 × 53.34 × 1.60 mm, four copper layers. Electrical checks passed on the exact R06A artwork. USB enumeration, two-channel captures, silence across reset, and populated mating require a prototype.

## KiCad drawings

- [Native PCB](../../../hardware/R06A/M0-R06A-USB-CAN.kicad_pcb)
- [Dimensioned front and back placement](pcb-placement.svg)
- [Schematic PDF](schematic.pdf)
- [Net, pad, route width, layer and via inventory](routed-nets.csv)
- [F.Cu copper](copper-f-cu.svg)
- [In1.Cu copper](copper-in1-cu.svg)
- [In2.Cu copper](copper-in2-cu.svg)
- [B.Cu copper](copper-b-cu.svg)

Each copper plot includes the board outline. The CSV uses native pad names and reports track lengths by layer. Length totals include branches and exclude vias and planes. These drawings describe the source PCB identified by the SHA-256 column.
