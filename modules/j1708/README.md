# J1708 / J1587 receiver

**J1708-RX-R01** · Bench PCB · Routed · CAD checks pass · fixture testing pending

Captures legacy heavy-truck J1708 serial traffic through a dedicated, low-loading receive-only path.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-j1708/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/j1708/modules/j1708)

## Circuit and routing

J1708 is a differential serial interface. Use the exact OEM wiring before any field cable design. The R01 PCB accepts a controlled differential source on the bench and can present decoded logic levels to an external recorder. Supply and recorder isolation are external.

U1 pins 11 and 12 are the receiver inputs. Pins 3–5 are grounded, so the receiver is enabled and the driver is disabled. Pins 9 and 10 have unconnected pads with no tracks or vias. The PCB adds neither a termination nor a line bias resistor. Confirm actual unpowered loading and timing on a known fixture.

The two-layer layout routes the input pair directly to the receiver side of U1 and takes recorded data to the opposite edge. Both supply pins have local decoupling. The PCB reuses R06B's four mounting centers.

## Verification

- KiCad 10.0.5 ERC, DRC, opens and schematic parity are all zero.
- The populated CAD measures 61.50 × 53.34 × 5.84 mm and contains six solids including the PCB. Verify the mating cables and populated clearances separately.
- Measure input polarity, unpowered loading, common mode, and 9,600 bit/s timing on a synthetic fixture. J1587 decoding, vehicle transients, external isolation and OEM harness validation remain pending.

## Design files

- [Native KiCad and fixture notes](../../hardware/expansion/J1708-RX-R01)
- [Board file](../../hardware/expansion/J1708-RX-R01/J1708-RX-R01.kicad_pcb)
- [Full BOM](../../hardware/expansion/J1708-RX-R01/J1708-RX-R01-BOM.csv)
- [Populated STEP](../../mechanical/J1708-RX-R01-Populated.step)
- [KiCad ERC](../../docs/evidence/kicad-recheck-20270101/J1708-RX-R01-ERC.json)
- [KiCad DRC, opens and parity](../../docs/evidence/kicad-recheck-20270101/J1708-RX-R01-DRC.json)
- [Native Fusion archive](../../mechanical/J1708-RX-R01-Fixture.f3d)
