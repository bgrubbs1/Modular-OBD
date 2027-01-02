# SWCAN and fault-tolerant CAN receivers

**Interface** · Proposed PCB · Interface drawing · no routed PCB

Accommodates two legacy CAN physical layers where a high-speed differential CAN channel is unsuitable.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-legacy-can/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/legacy-can/modules/legacy-can)

## Circuit and routing

SWCAN and ISO 11898-3 fault-tolerant low-speed CAN require different PHYs, biasing and keyed cabling. Keep profiles independent and require receive-only hardware across reset for each. A common software CAN decoder does not make the electrical ports interchangeable.

Candidate devices include the onsemi NCV7356 and NXP TJA1055 family. Confirm exact devices, manufacturer support, timing, manufacturing availability and isolated domain design before PCB release.

## Verification

- Load, silent mode, physical-layer error modes and wake-state behavior are pending.
