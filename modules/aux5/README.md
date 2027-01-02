# AUX5 regulated 5 V distribution

**R01** · PCB · CAD verified · bench pending

Distributes an existing regulated 5 V supply to compatible boards with reverse-current blocking and current limiting.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-aux5/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/aux5/modules/aux5)

## Circuit and routing

The LM66100 routes power forward while guarding against reverse current. The latching TPS2553-1 switch limits load fault current. Paired contacts and widened copper carry supply and return on the regulator side. The board is independent of R06A vehicle wiring and never takes 12 V or 24 V directly.

The PCB's service edge notches leave room for lower field connectors. Isolated CAN bus return current, UNO Q supply, and AUX5 ground remain separately documented domains. Measure the load before choosing the upstream supply.

## Verification

- R01 passed ERC, DRC, connectivity, and schematic parity with the additional rules enabled. [Native KiCad reports](../../docs/evidence/kicad-recheck-20270101/README.md#routed-expansions)
- Current limit, recovery after a fault, two-channel load, thermal margin and shutdown backfeed remain physical checks.

## Design files

- [KiCad and circuit](../../hardware/expansion/AUX5-R01)
- [Board file](../../hardware/expansion/AUX5-R01/AUX5-R01.kicad_pcb)
- [Full BOM](../../hardware/expansion/AUX5-R01/AUX5-R01-BOM.csv)
- [Prototype fabrication and placement](../../manufacturing/AUX5-R01)
- [Populated STEP](../../mechanical/AUX5-R01-Populated.step)
