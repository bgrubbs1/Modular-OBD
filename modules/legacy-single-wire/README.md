# LIN and K-line receivers

**Interface** · Proposed PCB · Interface drawing · no routed PCB

Provides independent receive-only channels for LIN and ISO 9141/KWP2000 where the vehicle exposes them.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-legacy-single-wire/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/legacy-single-wire/modules/legacy-single-wire)

## Circuit and routing

LIN timing, bias and field voltages differ from K-line. Keep separate front ends and connector keys and capture existing traffic without adding a master pull-up or initiation path. Confirm each receiver's input impedance and behavior while unpowered.

A quiet K-line is common when there is no compatible diagnostic tool making requests. No new master, fast initialization or wake procedure is included in the passive layer.

## Verification

- Resolve explicit power-off load, default mode behavior, actual line thresholds, fault survival, timestamping and receiver isolation before routing release.
