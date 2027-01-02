# Automotive Ethernet capture

**Interface** · Proposed PCB family · Interface drawing · no routed PCB

Reserves separate 10BASE-T1S, 100BASE-T1 and 1000BASE-T1 front ends for a documented capture path.

[How to use](USE.md) · [Interface and routing drawings](drawings/interface.md) · [Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · [Skill](skills/modular-obd-automotive-ethernet/SKILL.md) · [Development branch](https://github.com/bgrubbs1/Modular-OBD/tree/module/automotive-ethernet/modules/automotive-ethernet)

## Circuit and routing

10BASE-T1S multidrop and point-to-point 100/1000BASE-T1 need separate PHY, topology and capture designs. Link configuration and capture transport come from the target; the unqualified CAN host header does not establish a suitable high-speed interface.

When recorded, DoIP, SOME/IP and TSN traffic can be analyzed using the matching host tools. Electrical link lock, mirrored traffic visibility and full-rate delivery are distinct validation tasks.

## Verification

- Pending exact speed/profile, topology, qualification, capture bandwidth, PHY sleep states, plant drawing and physical fit.
