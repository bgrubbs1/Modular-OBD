# Protected 12/24 V power layer

**Interface** · Proposed PCB · Interface drawing · no routed PCB

A separate dedicated power layer for an independently specified vehicle or bench supply, feeding regulated 5 V to AUX5.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-truck-power/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/truck-power/modules/truck-power)

## Circuit and routing

Keep the vehicle feed separate from the CAN field cables and from the 3.3 V host interface. The AUX5-R01 receives an already regulated 5 V supply only. A compact prototype based on a commercial converter that allows 9–36 V would require a conditioned inlet, power-path analysis, and measured transient survival before the raw truck supply is considered.

Specify the cold-crank voltage and startup behavior, jump-start and load-dump envelope, converter derating, fault currents, fusing and return scheme from the intended installation. The 9–36 V candidate operating range is neither a transient rating nor a verified operating envelope for the assembled layer.

## Verification

- Board thickness, standoff length, converter part choice and conformance remain open. Require loaded thermal, transient, reverse polarity, short and brownout testing.
