# How to use

Use AUX5 for a current-limited regulated 5 V feed to an expansion such as CAN34.

1. Compare the keyed J1 input and J2 output with the drawing. Check input polarity with a current-limited, regulated bench source.
2. Qualify the board with a dummy load. Measure latch-off threshold, recovery, voltage drop, temperature and reverse feed.
3. Connect the measured output to the expansion's 5 V input only after the load budget and sequencing pass.

**Current status** · Routed and KiCad checked. Load and reverse-block performance need bench measurements. [AUX5 bench notes](../../hardware/expansion/AUX5-R01/README.md)
