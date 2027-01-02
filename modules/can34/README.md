# Multi-CAN expansion · channels 3 and 4

**R02** · PCB · CAD verified · bench pending

Adds two separate isolated CAN FD receive paths to the two on the base.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-can34/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/can34/modules/can34)

## Circuit and routing

Each channel has its own MCP2518FD and ADM3055E. The field connectors carry CAN_H, CAN_L and that channel’s isolated return. The two field returns are separate domains. The hardware holds both ADM3055E PHYs silent, both controller TXCAN pins are disconnected, and the board has no permanent line termination. J2 host VIO and J3 regulated 5 V are separate feeds.

R06A and CAN34 can expose four logical channels once J8, service firmware and power integration are confirmed. Assign permanent channel identifiers and check independent count, frequency, BRS flags, clock error and loss in the simultaneous synthetic bench run. Further boards require a new host link, channel inventory and total USB bandwidth budget.

## Verification

- R02 passed ERC, DRC, connectivity, and schematic parity with the additional rules enabled. [Native KiCad reports](../../docs/evidence/kicad-recheck-20270101/README.md#routed-expansions)
- The nominal adjacent AUX5-to-CAN34 copper spacing in the checked stack is 8.50 mm. Independent capture, hardware silence, boot backfeed and the cable bend are bench acceptance gates.

## Design files

- [KiCad and circuit](../../hardware/expansion/CAN34-R02)
- [Board file](../../hardware/expansion/CAN34-R02/CAN34-R02.kicad_pcb)
- [Full BOM](../../hardware/expansion/CAN34-R02/CAN34-R02-BOM.csv)
- [Prototype fabrication and placement](../../manufacturing/CAN34-R02)
- [Populated STEP](../../mechanical/CAN34-R02-Populated.step)
- [J8 mapping](../../hardware/expansion/R06A-J8.csv)
- [Bench plan](../../docs/four-channel-bench.md)
