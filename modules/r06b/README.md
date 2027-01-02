# UNO Q stack companion

**R06B** · PCB · CAD verified · bench pending

Carries M0 log data in one direction to the optional UNO Q and locates its physical mating features.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-r06b/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/r06b/modules/r06b)

## Circuit and routing

The bottom companion follows the official UNO Q mating model. Four fasteners share the spacer and retention axes. The UNO Q uses its own supply.

Modeled R06A-to-R06B PCB face separation is 3.60 mm. Combined outer height with the UNO Q is 32.71 mm including the plug. Use the documented local Fusion updater and versioned STEP files for the exact native base geometry.

## Verification

- PCB size 61.50 × 53.34 × 1.60 mm, two copper layers. CAD and track continuity verified. Verify connector engagement, electrical isolation, and receipt of logs with a populated UNO Q stack.

## Design files

- [KiCad and net design](../../hardware/R06B)
- [Board file](../../hardware/R06B/M0-R06B-STACK.kicad_pcb)
- [Full BOM](../../hardware/R06B/R06B-BOM.csv)
- [PCBWay quote files](../../manufacturing/R06B)
- [Official-model assembly](../../mechanical/Modular-OBD-R06-UNO-Q-Mated-Detail.f3d)
- [Dimensioned assembly](../../mechanical/Modular-OBD-R06-Fit-Drawings.pdf)
