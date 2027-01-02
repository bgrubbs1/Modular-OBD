<div class="obd-title" markdown="1">

![](media/grubbus-logo.jpg){ .obd-mark width=240 height=135 }

# GrubBUS

</div>

<div class="obd-hero" markdown="1">
<div class="obd-intro" markdown="1">

**GrubBUS is an open-source, stackable, listen-only vehicle-network capture prototype.** The M0 Base Block is designed to record up to two isolated Classical CAN or CAN FD channels over USB-C. Use the offline sample to inspect frames and compare logs in CANExplorer. **Live-vehicle testing is pending.**

[Try a sample capture](modules/logic.md#run-the-offline-example){ .md-button .md-button--primary }
[See the milestones](#milestone-ladder){ .md-button }

</div>
<div class="obd-render" markdown="1">
[![The assembled M0 base with its two circuit boards, USB-C and J1962 plug](media/modular-obd-r06-standalone.png)](hardware/cad.md)
</div>
</div>

## Verified now

- **PCB designs.** The M0 base and four routed add-on or bench boards passed KiCad electrical, routing, and schematic parity checks. [KiCad reports](verification/kicad.md)
- **Capture software.** The Windows tools and CANExplorer processed synthetic captures. [Run the offline example](modules/logic.md#run-the-offline-example)
- **Mechanical CAD.** The nominal fit model includes the official UNO Q geometry. [CAD and fit drawings](hardware/cad.md)

Bench qualification covers bus loading, termination, and behavior during startup, reset, and power loss. [Bench plan](verification/bench.md)

## Milestone ladder

The populated-hardware milestones are pending.

1. **Two CAN channels over USB.** Populate M0 and match both USB receive streams to known frames on an isolated bench fixture.
2. **Four simultaneous CAN channels.** Add CAN34 and its qualified supplies. Verify all four isolated streams and measure timing and frame loss.
3. **Headless UNO Q logging.** Verify the one-way log link and confirm that the separately powered UNO Q can record without a tethered computer.
4. **Protocol blocks and power pancakes.** Qualify the J1850 and J1708 receivers and the vehicle-specific J1939 harness. Develop LIN/K-line and automotive Ethernet capture, and qualify the planned 18 V and 24 V power layers.

## How it stacks

<div class="obd-stack" markdown="1">
<div markdown="1">

- **Above the base** · Add the function block for the job, such as two more CAN channels. Use a [power pancake](#when-you-need-a-power-pancake) when the setup needs a separate supply.
- **In the middle** · R06A and R06B go together as one M0 Base Block. R06A connects directly to the computer for USB capture.
- **Below the base** · The optional Arduino UNO Q mates through R06B for local logging and analysis. It uses its own supply.

The four shared screws hold the stack together and carry the spacers. To add or remove a block, power down, use the screw and spacer stack, and connect the keyed data and power links shown in its drawing. Check fit and cable access for the chosen combination. [System logic and setup](modules/logic.md)

</div>
<div class="obd-render" markdown="1">

[![Exploded CAD showing the two M0 boards, four screw and spacer axes, and the optional Arduino UNO Q underneath](media/modular-obd-r06-exploded.png){ loading=lazy }](hardware/cad.md)

</div>
</div>

## The physical roadmap

Five block families include the base. A sixth family stays in reserve.

| Group | What it’s for |
| --- | --- |
| [M0 Base Block](modules/boards/r06a.md) | Direct USB capture of the first two CAN channels. |
| [Extra CAN](modules/boards/can34.md) | Two additional isolated channels, CAN 3 and 4, on the same USB session. |
| [Light-truck and legacy](modules/boards/legacy-j1850.md) | The J1850 receiver is the starting point for the Ford Ranger. Other legacy bus interfaces are planned in this group. |
| [Heavy truck](modules/boards/truck-j1939.md) | J1939 on a matching CAN harness. J1708 uses its own receiver for trucks with the older serial bus. |
| [Professional and specialty](modules/choose.md) | Planned interfaces for specialized networks such as automotive Ethernet, CAN XL, FlexRay, or MOST. |

Vehicle-specific harnesses can reuse a compatible CAN input, including a Polaris UTV once its connector and bus are confirmed. The {{MODULE_ENTRY_COUNT}} entries in the drawing gallery index the individual boards, harnesses, and interface studies across the roadmap. [Drawings and use guides](modules/index.md)

## When you need a power pancake

A **power pancake** is an optional thin board that provides a separate power feed. A suitable computer USB-C port powers the base on its own.

| Setup | Power needed |
| --- | --- |
| M0 connected to a computer | USB-C supplies the base with 5 V. CAN 2 also needs the base’s USB-C current check to pass. |
| M0 away from computer USB power | Provide a qualified regulated 5 V source through the base’s USB-C input. The J1962 battery contact is unwired on this revision. A vehicle-powered feed needs its own qualification. |
| R06B with an UNO Q | Power the UNO Q independently. The M0 base still gets its own USB-C supply. |
| CAN34 expansion | Supply separate regulated 5 V and a qualified 3.3 V logic reference. [AUX5](modules/boards/aux5.md) distributes already regulated 5 V. |

Two power pancakes are reserved on the roadmap. The **18 V** option is for an add-on that requires that supply. The [**24 V truck** option](modules/boards/truck-power.md) would accept a truck feed through a protected input and supply regulated power downstream. Both are future options. [Power flow and bench checks](modules/logic.md#power-flow)

## Open source and PCBWay { #current-build }

The native KiCad designs, Gerbers, BOMs, placement files, and firmware are available on GitHub. [GrubBUS source](https://github.com/bgrubbs1/Modular-OBD) · [Open-source licenses](hardware/licenses.md) · [Capture software](software/index.md)

Suggestions, new modules, and remixes are welcome. [Suggest an addition](https://github.com/bgrubbs1/Modular-OBD/issues) · [Fork to make your own version](https://github.com/bgrubbs1/Modular-OBD/fork) · [Contribute a change](https://github.com/bgrubbs1/Modular-OBD/pulls)

The documented PCBWay quote covers **one M0 Base Block**, with five copies of each of its two PCB designs and one assembled pair. Start with the board files and settings in the manufacturing package. [Manufacturing package](hardware/manufacturing.md) · [PCBWay prototype quote](https://www.pcbway.com/orderonline.aspx)

## Project credits

Macchina's open M2 hardware inspired the modular design. The assembly uses Arduino's official UNO Q geometry and adapted board artwork under CC BY-SA 4.0. CANExplorer informed the module selection guide and is the capture viewer used in software tests. [Macchina hardware](https://github.com/macchina/m2-hardware) · [Arduino UNO Q](https://docs.arduino.cc/hardware/uno-q/) · [CANExplorer](https://akj7.github.io/CANExplorer/) · [Software credits](https://github.com/bgrubbs1/Modular-OBD-Software/blob/main/CREDITS.md)

[Public hardware source revision {{SHORT_REVISION}}]({{SOURCE_URL}}/tree/{{REVISION}})
