# GrubBlox

<div class="obd-hero" markdown="1">
<div class="obd-intro" markdown="1">

**Record and inspect vehicle network traffic.** The M0 Base Block is a compact prototype designed to capture one or two isolated CAN or CAN FD channels over USB-C. Use a computer to record traffic already on the bus, compare logs, and inspect known signals in CANExplorer.

[Try a sample capture](modules/logic.md#run-the-offline-example){ .md-button .md-button--primary }
[See how it stacks](#how-it-stacks){ .md-button }

</div>
<div class="obd-render" markdown="1">
[![The assembled M0 base with its two circuit boards, USB-C and J1962 plug](media/modular-obd-r06-standalone.png)](hardware/cad.md)
</div>
</div>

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

## Current build

The PCBWay quote covers **one M0 Base Block**, with five copies of each of its two PCB designs and one assembled pair. The base and four routed add-on or bench boards have clean KiCad reports. Windows capture and CANExplorer have been checked with synthetic data. Populated USB capture, power, and physical fit still need bench testing. [Manufacturing package](hardware/manufacturing.md) · [KiCad reports](verification/kicad.md) · [Capture software](software/index.md)

## Project credits

Macchina's open M2 hardware inspired the modular design. The assembly uses Arduino's official UNO Q geometry and adapted board artwork under CC BY-SA 4.0. CANExplorer informed the module selection guide and is the capture viewer used in software tests. [Macchina hardware](https://github.com/macchina/m2-hardware) · [Arduino UNO Q](https://docs.arduino.cc/hardware/uno-q/) · [CANExplorer](https://akj7.github.io/CANExplorer/) · [Software credits](https://github.com/bgrubbs1/Modular-OBD-Software/blob/main/CREDITS.md)

[Public hardware source revision {{SHORT_REVISION}}]({{SOURCE_URL}}/tree/{{REVISION}})
