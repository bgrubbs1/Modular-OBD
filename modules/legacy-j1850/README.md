# Light-truck J1850 PWM / VPW receiver

**J1850-RX-R01** · Bench PCB · Routed · CAD checks pass · fixture testing pending

Separates the Ford two-wire PWM receive path from GM Class 2 single-wire VPW.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-legacy-j1850/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/legacy-j1850/modules/legacy-j1850)

## Circuit and routing

The first Ranger evidence is for a U.S. 2006 2WD 2.3 L VIN-D manual. Its service description includes SCP, CAN and ISO 9141 at the diagnostic connector and identifies SCP for tool-to-PCM communication. These details guide the eventual field interface. The R01 PCB is a synthetic-fidelity fixture front end with no vehicle-facing cable specified.

R1–R6 attenuate each input with a separate 47 kΩ / 22 kΩ divider. U1 uses the same reference for both PWM legs and a separate reference for VPW. R7–R10 set the references. The nominal input-side switch points at a 5.00 V reference rail are 2.466 V for PWM and 3.770 V for VPW. These are fixture values. R11–R13 pull up the three outputs from an external 3.3 V source.

The two-layer layout uses a contiguous front-side ground fill with through-via transitions for crossing signals. J1 and J2 are on opposite service edges, and the four mounting centers are copied from R06B. The fixture leaves the capture and power isolation boundary external to the board.

## Verification

- KiCad 10.0.5 ERC, DRC, opens and schematic parity are all zero. The schematic and PCB are in the design folder.
- The populated CAD measures 61.50 × 53.34 × 5.84 mm and contains 21 solids including the PCB. Stacked mating and cable tolerances remain unmeasured.
- Use defined 0–8 V synthetic signals. Measure thresholds, false edges with slow or noisy transitions, pulse distortion, and input loading powered and unpowered. A compliant protected vehicle tap, external isolation, and dual protocol decoding remain open.

## Design files

- [Native KiCad and fixture notes](../../hardware/expansion/J1850-RX-R01)
- [Board file](../../hardware/expansion/J1850-RX-R01/J1850-RX-R01.kicad_pcb)
- [Full BOM](../../hardware/expansion/J1850-RX-R01/J1850-RX-R01-BOM.csv)
- [Populated STEP](../../mechanical/J1850-RX-R01-Populated.step)
- [KiCad ERC](../../docs/evidence/kicad-recheck-20270101/J1850-RX-R01-ERC.json)
- [KiCad DRC, opens and parity](../../docs/evidence/kicad-recheck-20270101/J1850-RX-R01-DRC.json)
- [First Ranger and Polaris references](../../hardware/expansion/Vehicle-Interfaces.md)
- [Native Fusion archive](../../mechanical/J1850-RX-R01-Fixture.f3d)
