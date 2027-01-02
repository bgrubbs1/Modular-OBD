# M0 USB CAN base

**R06A** · PCB · CAD verified · bench pending

The base board captures two isolated CAN channels to a computer over its own USB-C port. The optional UNO Q is a second host for decoded or recorded data.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-r06a/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/r06a/modules/r06a)

## Circuit and routing

R06A uses one ADM3055E per vehicle-side CAN domain and two CAN FD controllers in U1. The electrical domains stay separate through the integrated isolated power and signal barriers. Read the net inventory and four individual copper drawings alongside the schematic for channel and USB routes.

USB is the base's standalone host path. U1 is owner-installed under the quoted assembly configuration. J8 requires its own fitment and validation before it can carry CAN34 host signals. R06A base capture performance and hardware-enforced silence remain bench gates.

## Verification

- PCB size 80.00 × 53.34 × 1.60 mm, four copper layers. Electrical checks passed on the exact R06A artwork. USB enumeration, two-channel captures, silence across reset, and populated mating require a prototype.

## Design files

- [KiCad and net design](../../hardware/R06A)
- [Board file](../../hardware/R06A/M0-R06A-USB-CAN.kicad_pcb)
- [Full BOM](../../hardware/R06A/R06A-BOM.csv)
- [PCBWay quote files](../../manufacturing/R06A)
- [Model](../../mechanical/R06A-Native-Geometry.step)
- [Verification](../../docs/verification.md)
