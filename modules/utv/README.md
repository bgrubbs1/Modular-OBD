# Polaris UTV field harness

**Interface** · Proposed harness · Interface drawing · exact vehicle identification pending

Reuses an isolated CAN port where a known Polaris diagnostic connector exposes the target bus.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-utv/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/utv/modules/utv)

## Circuit and routing

More than one Polaris NorthStar model has cabin A/C. Select the vehicle profile from the model badge and year before laying out or wiring a vehicle-side connector. A passive capture can show existing frames on an exposed bus and does not command cabin HVAC.

Treat accessible diagnostic traffic, a documented network and confirmed HVAC message decoding as separate evidence items. Store only public reference material and manufactured harness drawings that match the chosen model.

## Verification

- Exact trim, year, connector manufacturer, mating drawing, compatible bus, which messages can be observed and enclosure strain relief remain open.

## Design files

- [Polaris evidence and source links](../../hardware/expansion/Vehicle-Interfaces.md)
