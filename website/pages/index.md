# Modular OBD

<div class="obd-hero" markdown="1">
<div class="obd-intro" markdown="1">

Modular OBD is a compact vehicle-data capture prototype. The M0 base has two isolated CAN FD receive channels and connects directly to a computer over USB-C. Add the Arduino UNO Q for local logging or CAN34 for two more independent buses.

[System logic and setup](modules/logic.md){ .md-button .md-button--primary }
[Get Windows capture](software/index.md){ .md-button }

</div>
<div class="obd-render" markdown="1">
[![Standalone Modular OBD R06 with two green PCBs, USB-C, and a black J1962 plug](media/modular-obd-r06-standalone.png)](hardware/cad.md)
</div>
</div>

## The stack

| Option | What it adds |
| --- | --- |
| Standalone M0 | R06A and R06B form the base. R06A provides USB-C and the first two CAN channels. |
| M0 with Arduino UNO Q | The optional UNO Q mates beneath R06B for local logging and analysis. |
| M0 with CAN34 | Adds two isolated CAN FD receive paths. Requires J8 and qualified 3.3 V VIO and regulated 5 V supplies. |

See the [assembled and exploded CAD](hardware/cad.md), [module catalogue](modules/index.md), or [board BOMs and factory files](hardware/boms.md).

## Verification

The M0 base and four routed expansions passed KiCad ERC, DRC, connectivity, and schematic parity checks. CANExplorer interoperability passed on synthetic fixtures. Fit, power, and capture on populated hardware still need bench verification. [Native KiCad reports](verification/kicad.md) · [Bench plan](verification/bench.md)

## Project credits

Macchina's open M2 hardware inspired the modular design. The assembly uses Arduino's official UNO Q geometry and adapted board artwork under CC BY-SA 4.0. CANExplorer informed the module selection guide and is the capture viewer used in software tests. [Macchina hardware](https://github.com/macchina/m2-hardware) · [Arduino UNO Q](https://docs.arduino.cc/hardware/uno-q/) · [CANExplorer](https://akj7.github.io/CANExplorer/) · [Software credits](https://github.com/bgrubbs1/Modular-OBD-Software/blob/main/CREDITS.md)

[Public hardware source revision {{SHORT_REVISION}}]({{SOURCE_URL}}/tree/{{REVISION}})
