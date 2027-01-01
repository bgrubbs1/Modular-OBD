# KiCad recheck on 2027-01-01

KiCad CLI 10.0.5 checked the designs at [hardware commit `a4afc07`](https://github.com/bgrubbs1/Modular-OBD/tree/a4afc071f66c331455f5995cc3482579adce2554). The DRC runs refilled zones and checked schematic-to-PCB parity. [Input hashes and report inventory](manifest.json)

## R06 base

The base boards were checked using their committed project settings. The reports list any disabled checks in `ignored_checks`.

| Board | ERC findings | DRC findings | Opens | Parity mismatches | Native reports |
| --- | ---: | ---: | ---: | ---: | --- |
| R06A | 0 | 0 | 0 | 0 | [ERC](R06A-ERC.json) · [DRC](R06A-DRC.json) |
| R06B | 0 | 0 | 0 | 0 | [ERC](R06B-ERC.json) · [DRC](R06B-DRC.json) |

## Routed expansions

Each expansion run included error, warning, and exclusion severities. The project copies set the nine ERC and DRC checks listed below to warning where they were disabled. The native reports list zero ignored checks and zero findings.

| Board | Function | ERC findings | DRC findings | Opens | Parity mismatches | Native reports |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| CAN34-R02 | Two additional isolated CAN FD receive channels | 0 | 0 | 0 | 0 | [ERC](CAN34-R02-ERC.json) · [DRC](CAN34-R02-DRC.json) |
| AUX5-R01 | Regulated 5 V distribution | 0 | 0 | 0 | 0 | [ERC](AUX5-R01-ERC.json) · [DRC](AUX5-R01-DRC.json) |
| J1850-RX-R01 | J1850 PWM/VPW receive fixture | 0 | 0 | 0 | 0 | [ERC](J1850-RX-R01-ERC.json) · [DRC](J1850-RX-R01-DRC.json) |
| J1708-RX-R01 | J1708/J1587 receive fixture | 0 | 0 | 0 | 0 | [ERC](J1708-RX-R01-ERC.json) · [DRC](J1708-RX-R01-DRC.json) |

- ERC covered `footprint_filter`, `four_way_junction`, `simulation_model_issue`, and `single_global_label`.
- DRC covered `footprint_filters_mismatch`, `footprint_type_mismatch`, `missing_courtyard`, `track_not_centered_on_via`, and `tuning_profile_track_geometries`.

The populated base and all four routed expansions still need physical qualification. CAN34 requires the J8 connection, host VIO, and a regulated 5 V feed. AUX5 distributes that regulated supply. The two legacy receivers have synthetic bench acceptance plans. [Base and fit checks](../../verification.md) · [Four-channel bench checks](../../four-channel-bench.md) · [Expansion drawings and BOMs](../../../hardware/expansion/README.md)

## Harnesses and planned modules

The J1939 Type II harness has a drawing, wire schedule, and continuity plan. Its vehicle connector mapping needs OEM confirmation. The Polaris UTV harness awaits the exact model, year, and connector. Protected 12/24 V power, LIN/K-line, SWCAN and fault-tolerant CAN, automotive Ethernet, CAN XL, FlexRay, MOST, and sensor/RF additions remain at interface design. [Module catalogue and development branches](../../../modules/README.md)
