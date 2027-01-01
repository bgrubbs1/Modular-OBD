# Multi-CAN expansion · channels 3 and 4 manufacturer materials

Revision **R02**. Source pages and exact BOM document links are listed below.
PDFs, CAD archives, and product page snapshots downloaded from public supplier endpoints are retained in the local `cache/` folder. The receipt records the content type, bytes, origin and SHA-256 for each retrieved file.

## Source register

| Document or product page | Applies to | Local result |
| --- | --- | --- |
| [Microchip MCP2518FD product, datasheet and CAD](https://www.microchip.com/en-us/product/MCP2518FD) | Two CAN FD controllers | HTTP 403 · supplier link retained |
| [Microchip MCP2518FD datasheet](https://ww1.microchip.com/downloads/en/DeviceDoc/MCP2518FD-External-CAN-FD-Controller-with-SPI-Interface-DS20006027B.pdf) | Controllers | HTTP 403 · supplier link retained |
| [Analog Devices ADM3055E/ADM3057E datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/adm3055e-adm3057e.pdf) | PHYs | Supplier link retained · The read operation timed out |
| [JST GH 1.25 mm connector catalog](https://www.jst-mfg.com/product/detail_e.php?series=105) | CAN34 keyed connectors | `cache/jst-gh.html` |
| [TXU0304PWR](https://www.ti.com/lit/ds/symlink/txu0304.pdf) | U7 TXU0304PWR | `cache/bom-be41076b09f5.pdf` |
| [TXU0204PWR](https://www.ti.com/lit/ds/symlink/txu0204.pdf) | U8 TXU0204PWR | `cache/bom-ba132aed828c.pdf` |
| [TLV75533PDBVR](https://www.ti.com/lit/ds/symlink/tlv755p.pdf) | U9 TLV75533PDBVR | `cache/bom-d71dbd1c98c1.pdf` |
| [ASE-40.000MHZ-LC-T](https://abracon.com/Oscillators/ASE.pdf) | Y1 ASE-40.000MHZ-LC-T | HTTP 404 · supplier link retained |
| [MCP2518FD-E/SL](https://ww1.microchip.com/downloads/en/DeviceDoc/External-CAN-FD-Controller-with-SPI-Interface-DS20006027B.pdf) | U3 MCP2518FD-E/SL, U4 MCP2518FD-E/SL | `cache/bom-4930106906d6.pdf` |
| [PESD2CANFD36VT-QR](https://www.nexperia.com/product/PESD2CANFD36VT-Q) | TVS3 PESD2CANFD36VT-QR, TVS4 PESD2CANFD36VT-QR | HTTP 403 · supplier link retained |

[Download receipt](coverage.json) · [Refresh documentation](../../../docs/module-development.md#manufacturer-materials)

The BOM has 52 referenced placement or harness rows. 37 have no exact source URL in the native BOM. [Per-row sourcing coverage](bom-sources.csv)
