# How to use

Use R06A for two isolated receive channels on a computer. Its USB-C port carries capture data independently of the UNO Q.

1. Check the assembly variant against the BOM. Install and inspect owner-fitted U1 and confirm the exact J1 and J7 connectors before bench bring-up.
2. On the isolated fixture, qualify USB enumeration with the two-channel receive image. Use the one- or two-channel launcher and confirm that J1 traffic appears as `can0` and J7 traffic as `can1`. CAN 2 needs the USB-C current gate satisfied.
3. Compare frame counts, rates and channel identity with the fixture source. Check electrical silence at startup, reset and USB reconnect.

**Current status** · Routed and KiCad checked. Populated USB enumeration, sustained capture and hardware silence remain to be measured. [Assembly](../../docs/assembly.md) · [Bench checks](../../docs/four-channel-bench.md)
