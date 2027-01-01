---
name: modular-obd-legacy-can
description: "Review SWCAN and fault-tolerant CAN receivers design and offline evidence. Use for its revision, connectors, drawings, BOM, or bench checks."
---

# SWCAN and fault-tolerant CAN receivers

1. Call the module's `module_info` and `module_ports` tools for revision, evidence, and connector names.
2. Resolve artifact paths in the Modular OBD repository. Read the module README and interface drawing before drawing conclusions.
3. State CAD checks, fixture measurements, and vehicle qualification separately. Use the board's verification section for the required bench checks.
4. For an existing compact `candump` log pasted by the operator, use `summarize_candump`. Report recorded counts and the capture interval. Treat upstream loss as unknown without independent generator counts.

The runtime accepts local metadata and supplied text. Use saved or synthetic records for analysis.
