# How to use

Use this keyed Type II harness when the documented truck bus is J1939 on CAN. Use the separate [J1708 guide](../j1708/USE.md) for the older serial interface.

1. Check the exact chassis connector, cavity functions and bus settings against the OEM wiring. Match them to the drawing and wire schedule.
2. Check end-to-end continuity, open cavities and termination on a fixture before connecting the harness to an isolated CAN field port. The current schedule leaves vehicle battery and shield unconnected.
3. Verify a known set of extended-ID fixture frames before attempting protocol decoding. Confirm the transport variant separately if the target uses J1939-22.

**Current status** · R01 drawing and wire schedule are available. OEM mapping and a tested harness remain pending.
