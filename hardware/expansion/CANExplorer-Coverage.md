# CANExplorer coverage by physical interface

CANExplorer handles capture, logging, filtering, signal databases and protocol decoding in software. Board count is driven by physical signal and connector differences. [CANExplorer features](https://akj7.github.io/CANExplorer/) · [Supported interfaces](https://akj7.github.io/CANExplorer/reference/interfaces/) · [Protocol decoding](https://akj7.github.io/CANExplorer/user-guide/protocols/)

| Capability | Smallest hardware path | Acceptance needed |
| --- | --- | --- |
| Classical CAN and CAN FD, channels 1–4 | R06A plus CAN34-R02, with separate isolated field ports | M463 USB capture and simultaneous four-channel recording under synthetic load |
| J1939 and J1939-22, ISOBUS, RV-C, NMEA 2000, CANopen and DeviceNet observation | Reuse a compatible CAN physical layer and use a keyed segment-specific harness | Validate connector, power isolation, bus type and speed independently for each installation |
| J1708/J1587 | Separate high-impedance J1708 receive front end and serial capture | J1708 timing and message capture on a fixture |
| J1850 PWM for Ford and VPW for GM Class 2 | One optional legacy PCB with distinct receive circuits | Verify PWM and VPW thresholds and timing separately. The documented CANExplorer J1850 adapter path is VPW. [CANExplorer J1850 guide](https://akj7.github.io/CANExplorer/user-guide/j1850/) |
| LIN and K-line/KWP2000 | Separate single-wire physical interfaces on the legacy PCB | Qualify the individual voltage levels, idle behavior and capture formats. [CANExplorer LIN guide](https://akj7.github.io/CANExplorer/user-guide/lin/) |
| SWCAN and fault-tolerant low-speed CAN | Optional transceivers and keyed field connections on a legacy or separate add-on | Measure loading and verify PHY capabilities |
| Powersports and UTV | Reuse the CAN layer where documented. Use the exact OEM connector and a dedicated passive cable | Verify make, model, year and service connector pinout |
| Automotive Ethernet | Separate 10BASE-T1S, 100BASE-T1 or 1000BASE-T1 front end as applicable, with a suitable capture uplink | Measure physical capture and confirm link compatibility before claiming observed DoIP, SOME/IP or TSN decoding |
| CAN XL | Separate controller and physical layer | CAN XL hardware, host driver and CANExplorer interoperability |
| FlexRay and optical MOST | Separate future physical layers if a concrete target needs them | Independent capture validation and software support |
| Trace filtering, DBC/ARXML/LDF signals, logs and plots, observed ISO-TP and decoded trouble codes | Existing computer or optional UNO Q | Confirm supported adapter or import formats and use recordings or controlled synthetic data |
| Additional sensors, TPMS reception, GNSS/IMU, storage and wireless offload | Use the UNO Q where it already covers the role, add a separate front end for unmet sensor interfaces | Check timestamps, capture rates and module fit |

The vehicle interfaces here are passive observation paths. Offline simulation can use synthetic data or saved logs. Operating an OEM actuator is a separate service-tool capability.
