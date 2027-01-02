# How to use

Use CAN34 to add CAN 3 and 4 to the same R06A USB session.

1. Confirm the optional R06A J8 connector is fitted and match its keyed host harness to CAN34 J1. Compare the link against the interface drawing.
2. Qualify 3.3 V VIO at J2 and regulated 5 V at J3 separately. Verify rail sequencing, the separate field returns and off-state backfeed before attaching the expansion.
3. With the four-channel receive image on the isolated fixture, feed independent traffic into J4 and J5 along with the two base sources. Check `can2` and `can3` alongside `can0` and `can1`. Compare identity, timestamps and loss for each stream.

**Current status** · Routed and KiCad checked. J8 integration, all four physical streams and load performance remain bench gates. [Four-channel bench plan](../../docs/four-channel-bench.md)
