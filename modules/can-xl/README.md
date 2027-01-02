# CAN XL capture

**Interface** · Proposed PCB · Interface drawing · no routed PCB

Reserves a physical layer and host path for CAN XL capture when an exact controller and PHY can be qualified.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-can-xl/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/can-xl/modules/can-xl)

## Circuit and routing

Bit timing, CAN SIC XL physical-layer modes, maximum payload and host clocking each need validation. Reuse base mechanical constraints where they fit. Current R06A and CAN34 are CAN FD designs, and their CAN PHYs and host firmware were never verified for XL.

## Verification

- Exact controller, RX sample logging, PHY interoperability, thermal support, capture throughput and software support are unresolved.
