# FlexRay capture

**Interface** · Proposed PCB · Interface drawing · no routed PCB

Reserves a dedicated isolated receive layer for a documented FlexRay segment.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-flexray/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/flexray/modules/flexray)

## Circuit and routing

Separate FlexRay channels and existing termination topology remain explicit in the harness. A PHY candidate must match the identified network and remain silent through startup and resets. Select controller availability and decoder compatibility before committing a PCB.

## Verification

- Target topology, qualified parts, timing acceptance and software capture remain pending.
