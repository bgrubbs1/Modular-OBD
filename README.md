# Modular OBD

Modular OBD is a compact, two-board USB vehicle-data acquisition prototype. The R06A carrier has two isolated CAN FD channels and is designed for direct USB-C capture to a computer. The R06B companion lets the same stack mate with an optional Arduino UNO Q for local decoding, logging, and analysis.

**Prototype status.** Both R06 boards passed KiCad electrical and board checks. Standalone USB capture, physical mating, and operation on a vehicle remain unverified. These files document the engineering prototype.

| Board | Purpose | PCB size | Copper layers |
| --- | --- | --- | --- |
| [R06A](hardware/R06A/M0-R06A-USB-CAN.kicad_pro) | Nuvoton M463SGCAE, USB-C, two isolated CAN FD channels, J1962 plug | 80.00 × 53.34 × 1.60 mm | 4 |
| [R06B](hardware/R06B/M0-R06B-STACK.kicad_pro) | Stack connector, UNO Q mating headers, isolated one-way log link | 61.50 × 53.34 × 1.60 mm | 2 |

```mermaid
flowchart LR
    vehicle["J1962 and CAN 2 field port"] --- base["R06A · USB and dual CAN FD"]
    base --- pc["Computer over USB-C"]
    base --> companion["R06B · isolated log link"]
    companion --> uno["Optional Arduino UNO Q"]
    expansion["Future expansion"] -.-> base
```

The modeled stack has a **3.60 mm PCB face gap**. Its standalone envelope including the plug is **99.25 × 53.34 × 25.61 mm**. Adding the UNO Q raises the nominal height to **32.71 mm**. The four aligned mounting axes accommodate spacer sleeves on the same fasteners that retain the stack.

## Design files

- [R06A KiCad design and complete BOM](hardware/R06A)
- [R06B KiCad design and complete BOM](hardware/R06B)
- [PCBWay quote settings and exact upload files](manufacturing/README.md)
- [Assembly and sourcing notes](docs/assembly.md)
- [Populated STEP assemblies, UNO Q fit model, and bare board CAD](mechanical/README.md)
- [Mechanical interface, checks, and bench status](docs/verification.md)
- [File integrity manifest](SHA256SUMS.txt)

Open the `.kicad_pro` in each hardware directory with KiCad 10. Keep the supplied schematic, PCB, and project libraries together.

## Expansion

R06A provides four upper female header strips. R06B has the complementary mechanical positions for the UNO Q underneath. The implemented UNO Q connection is an isolated, one-way UART log path. The UNO Q has its own supply. The stack does not carry USB VBUS or raw J1962 pin 16 power to it.

Future boards can use the common mechanical footprint for CAN 3/4 or more channels, auxiliary power, light-truck and UTV interfaces, or a heavy-duty interface. These additions need their own electrical and mechanical qualification. The optional R06A J8 host-side link footprint is unpopulated. The current base contains two CAN channels.

[Download the AUX5 and CAN 3/4 engineering CAD and BOMs](hardware/expansion/README.md).

## Component references

- [Nuvoton M463SGCAE](https://www.nuvoton.com/products/microcontrollers/arm-cortex-m4-mcus/m463-can-fd-usb-hs-series/m463sgcae/?tab=1)
- [Analog Devices ADM3055E](https://www.analog.com/en/products/adm3055e.html)
- [Arduino UNO Q pinout and mechanical resources](https://docs.arduino.cc/hardware/uno-q/)
