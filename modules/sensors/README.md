# Auxiliary sensors and RF reception

**Interface** · Proposed add-ons · Interface drawing · sensor selection pending

Reserves add-ons for independent sensor inputs, TPMS reception, GNSS/IMU and capture storage when the UNO Q alone cannot provide them.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-sensors/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/sensors/modules/sensors)

## Circuit and routing

Keep onboard GNSS, IMU, TPMS radio receiving, 0–5 V analog inputs and dedicated sensors as distinct profiles. A radio front end for TPMS requires a chosen market and band. Any future powered sensor input requires its own ground reference and protection definition.

Use the UNO Q for storage, compute and communications where adequate. Correlate all logs against the same timebase and record calibration provenance separately for each profile.

## Verification

- Select a first sensor, accuracy, expected range and timestamp target before naming a circuit, footprint or mating height.
