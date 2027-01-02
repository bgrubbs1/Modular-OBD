# How to use

Use R06B when the M0 should pass recorded data to an Arduino UNO Q for local logging. The standalone computer connects directly to R06A instead.

1. With power off, check that R06A J9 and R06B J1 seat and the four fasteners align through the on-screw spacers. Check UNO Q header alignment, pin seating, and USB cable access with the actual hardware.
2. Use the UNO Q's independent power supply. Check the one-way log path against the drawing with a known fixture record and verify that it reaches the intended UNO Q receiver.
3. Confirm that R06A still enumerates and captures over its own USB connection when the UNO Q is absent.

**Current status** · Nominal R06A–R06B PCB face separation is 3.60 mm in CAD. Physical mating, power sequencing and UNO Q log ingest are pending. [Assembly](../../docs/assembly.md) · [Base verification](../../docs/verification.md)
