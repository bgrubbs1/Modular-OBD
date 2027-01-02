# How to use

Use this separate receiver on a synthetic J1708 bench fixture. Its output goes to an external recorder.

1. Check fixture polarity and recorder isolation against the drawing. J1 is the differential stimulus input and J2 is the 3.3 V fixture supply and receive-output header.
2. Record a known 9,600 bit/s pattern. Compare received polarity and timing with the source, and check line loading while the receiver is powered and unpowered.
3. Validate J1587 decoding against reference data before interpreting unknown traffic.

**Current status** · Routed and KiCad checked. Fixture timing, J1587 decode and vehicle-side qualification are pending.
