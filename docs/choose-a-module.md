# Choose a Modular OBD configuration

Start with the observed physical bus and the exact vehicle or fixture connector. A CAN frame format, a vehicle diagnostic service, a harness and a power source are separate choices.

```mermaid
flowchart TD
    A["What needs to be recorded?"] --> B{"Physical interface on the target?"}
    B -->|"OBD-II Classical CAN or CAN FD"| C["R06A USB-C standalone · CAN 1 and 2"]
    C --> D{"More than two independent buses?"}
    D -->|"Yes"| E["CAN34 · CAN 3 and 4 · J8 and separate regulated supplies"]
    D -->|"No"| F["Computer over M0 USB-C"]
    E --> F
    C -->|"Optional local logging"| G["R06B and Arduino UNO Q"]
    B -->|"Heavy truck diagnostic connector"| H["Verify OEM Deutsch cavity and segment"]
    H -->|"J1939 over CAN"| I["Type II cable and an isolated CAN channel"]
    H -->|"J1708 / J1587"| J["Dedicated J1708 receive layer"]
    B -->|"Ford SCP or GM Class 2"| K["Separate J1850 PWM and VPW receive paths"]
    B -->|"LIN, K-line, SWCAN or fault-tolerant CAN"| L["Use a matching legacy receive layer"]
    B -->|"Polaris or another UTV"| M["Confirm exact model, year, plug and network"]
    B -->|"Ethernet, CAN XL, FlexRay or MOST"| N["Select dedicated physical layer and capture host"]
    I --> F
```

| System | Typical task | Modular OBD path | What still needs proof |
| --- | --- | --- | --- |
| J1962 OBD-II, CAN | Record an existing bus | [R06A](../modules/r06a/README.md) via USB-C to computer | Standalone enumeration and reliable two-channel capture. Diagnostic requests such as retrieving a fault on demand require a tool that can talk to the ECU. |
| Parallel CAN or CAN FD buses | Capture up to four independent buses | [CAN34](../modules/can34/README.md) adds two isolated channels | J8 fitting, supply controls, synchronized four-channel testing, drop accounting |
| J1939 or J1939-22 | Observe truck CAN and decode traffic | [Truck Type II harness](../modules/truck-j1939/README.md) with the proper CAN channel | Physical connector, unused cavities, 250/500 kbit/s or FD profile from the exact vehicle. Some trucks also have a separate J1708 bus. |
| 12 V or 24 V truck power | Feed an independent accessory | [Dedicated power layer](../modules/truck-power/README.md) feeds a regulated rail. [AUX5](../modules/aux5/README.md) distributes existing 5 V. | Transients, reverse polarity, crank, thermal and source isolation |
| J1708/J1587 | Observe legacy truck differential serial traffic | [Dedicated J1708 receiver](../modules/j1708/README.md) | Passive input loading, timing, recorded reference waveform and serial decoding |
| 2006 Ford Ranger 2.3 L manual | Observe existing SCP/J1850 PWM traffic | [Light-truck receiver](../modules/legacy-j1850/README.md) | Exact vehicle, passive capture, independent PWM and VPW decode |
| Power sports and UTV | Find traffic exposed at an OEM connector | [UTV harness](../modules/utv/README.md), potentially using an existing isolated CAN port | Exact Polaris model, year, OEM pinout and exposed bus. HVAC command tests belong to the OEM service process. |
| Ethernet, CAN XL, FlexRay, MOST | Capture specialized physical networks | [Independent module and host profiles](../modules/README.md) | Applicable hardware, silent operation or qualifying mirrored capture, protocol decoding and throughput |

The same CAN physical layer may serve several protocol families. A validated connector and recording profile can be enough for CANopen, ISOBUS, RV-C, NMEA 2000 or DeviceNet. Check network power, topology, bit timing and adapter support for each installation. A profile that shares logic-level software does not imply interchangeable cables.

The adapter decision structure is informed by [CANExplorer’s adapter guide](https://akj7.github.io/CANExplorer/user-guide/adapters/). The table and flowchart describe the Modular OBD design. [Protocol coverage](../hardware/expansion/CANExplorer-Coverage.md) · [Module and branch catalogue](../modules/README.md)
