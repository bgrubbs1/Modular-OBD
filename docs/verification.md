# R06 verification

## Electrical CAD

The publication copies were checked again with KiCad 10.0.5, including zone refill and schematic parity. Their PCB file hashes matched the archived verification receipt. The 2027-01-01 recheck publishes both base boards' native reports and the expanded-rule results for four add-ons. [KiCad recheck and input hashes](evidence/kicad-recheck-20270101/README.md)

| Check | R06A | R06B |
| --- | --- | --- |
| ERC errors | 0 | 0 |
| DRC rule errors | 0 | 0 |
| Unrouted connections | 0 | 0 |
| Schematic to PCB mismatches | 0 | 0 |

The native design check found 8.441 mm and 8.390 mm minimum copper gaps from the host domain to isolated CAN domains 1 and 2 on R06A. The conservative board-to-board projection measured 8.425 mm and 8.390 mm. These are CAD measurements.

The mated link routes log TX, the 3.3 V host reference, and two host grounds across four contacts. R06B transfers the log path through its isolator to UNO Q D0 RX. The USB path and both isolated channels are on R06A. [Electrical verification data](evidence/R06-Electrical-Verification.json)

## Mechanical CAD

| Nominal check | Measurement |
| --- | --- |
| R06A to R06B PCB face gap | 3.60 mm |
| Modeled Hirose mating window | 3.50–3.75 mm |
| Spacer sleeve target on the screw axes | 3.55–3.65 mm |
| Minimum aligned header-tail gap | 1.62 mm |
| Nominal UNO Q contact insertion | 5.48 mm |
| Standalone, including J1962 plug | 99.25 × 53.34 × 25.61 mm |
| With UNO Q, including J1962 plug | 99.25 × 53.34 × 32.71 mm |
| Standalone above and below the J1962 axis | 15.81 / 9.80 mm |
| With UNO Q above and below the J1962 axis | 15.81 / 16.90 mm |

The nominal fit check modeled the board bodies, connector engagement, screw heads, spacer sleeves, and a 13 × 8 mm USB-C cable approach. It found no interference in the checked pairs. Standard Arduino UNO Q geometry is available from the manufacturer. [Populated fit measurements](evidence/R06-Populated-Fit.json) · [Official Arduino UNO Q mechanical resources](https://docs.arduino.cc/hardware/uno-q/)

## Bench work pending

1. Check USB enumeration and suspend with the UNO Q absent.
2. Verify USB-C power transitions and current draw.
3. Capture simultaneous synthetic traffic on both CAN channels and measure drops.
4. Verify connector seating, threaded assembly retention, and cable access on populated hardware.

The [M463 receive-only firmware and CANExplorer bridge](../firmware/m0-r06/README.md) passed synthetic capture tests. USB enumeration on the populated board, vehicle compatibility and sustained capture rates remain unverified.
