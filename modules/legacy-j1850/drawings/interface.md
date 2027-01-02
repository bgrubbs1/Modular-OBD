# Light-truck J1850 PWM / VPW receiver interface drawing

Revision **J1850-RX-R01**. Status **Routed · CAD checks pass · fixture testing pending**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Synthetic PWM pair and VPW line"]
    N1["Three 69 kΩ input dividers"]
    N2["TLV1704AQPWRQ1 signal thresholds"]
    N3["Three open-collector outputs at 3.3 V"]
    N4["External isolated recorder"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
```

| Port | Role | Contacts |
| --- | --- | --- |
| J1 | Three synthetic receive waveforms, 0–8 V relative to fixture ground | 1 PWM_PLUS_SENSE, 2 PWM_MINUS_SENSE, 3 VPW_SENSE, 4 FIXTURE_GND |
| J2 | Bench supply and timestamp recorder | 1 BENCH_5V, 2 RECORDER_3V3, 3 FIXTURE_GND, 4 PWM_PLUS_RX, 5 PWM_MINUS_RX, 6 VPW_RX |

## Mechanical and electrical checks

- KiCad 10.0.5 ERC, DRC, opens and schematic parity are all zero. The schematic and PCB are in the design folder.
- The populated CAD measures 61.50 × 53.34 × 5.84 mm and contains 21 solids including the PCB. Stacked mating and cable tolerances remain unmeasured.
- Use defined 0–8 V synthetic signals. Measure thresholds, false edges with slow or noisy transitions, pulse distortion, and input loading powered and unpowered. A compliant protected vehicle tap, external isolation, and dual protocol decoding remain open.

## KiCad drawings

- [Native PCB](../../../hardware/expansion/J1850-RX-R01/J1850-RX-R01.kicad_pcb)
- [Dimensioned front and back placement](pcb-placement.svg)
- [Schematic PDF](schematic.pdf)
- [Net, pad, route width, layer and via inventory](routed-nets.csv)
- [F.Cu copper](copper-f-cu.svg)
- [B.Cu copper](copper-b-cu.svg)

Each copper plot includes the board outline. The CSV uses native pad names and reports track lengths by layer. Length totals include branches and exclude vias and planes. These drawings describe the source PCB identified by the SHA-256 column.
