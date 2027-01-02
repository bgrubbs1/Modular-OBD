# J1708 / J1587 receiver interface drawing

Revision **J1708-RX-R01**. Status **Routed · CAD checks pass · fixture testing pending**.

[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)

```mermaid
flowchart LR
    N0["Differential J1708 waveform fixture"]
    N1["SN65HVD37D input A/B"]
    N2["Logic-level receive output"]
    N3["External isolated recorder"]
    N4["Offline J1587 decoder"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
```

| Port | Role | Contacts |
| --- | --- | --- |
| J1 | Differential signal generator bench input | 1 FIXTURE_A, 2 FIXTURE_B, 3 FIXTURE_GND |
| J2 | 3.3 V fixture supply and receive data to qualified recorder | 1 ISOLATED_BENCH_3V3, 2 RECEIVE_DATA, 3 FIXTURE_GND, 4 FIXTURE_GND |

## Mechanical and electrical checks

- KiCad 10.0.5 ERC, DRC, opens and schematic parity are all zero.
- The populated CAD measures 61.50 × 53.34 × 5.84 mm and contains six solids including the PCB. Verify the mating cables and populated clearances separately.
- Measure input polarity, unpowered loading, common mode, and 9,600 bit/s timing on a synthetic fixture. J1587 decoding, vehicle transients, external isolation and OEM harness validation remain pending.

## KiCad drawings

- [Native PCB](../../../hardware/expansion/J1708-RX-R01/J1708-RX-R01.kicad_pcb)
- [Dimensioned front and back placement](pcb-placement.svg)
- [Schematic PDF](schematic.pdf)
- [Net, pad, route width, layer and via inventory](routed-nets.csv)
- [F.Cu copper](copper-f-cu.svg)
- [B.Cu copper](copper-b-cu.svg)

Each copper plot includes the board outline. The CSV uses native pad names and reports track lengths by layer. Length totals include branches and exclude vias and planes. These drawings describe the source PCB identified by the SHA-256 column.
