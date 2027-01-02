# Module development and local tools

The [catalogue](../modules/README.md) links the Git branch, drawings and source inventory for every module. A branch can advance the corresponding module independently. Main records the latest integrated set.

## Files to keep in step

| File type | Update from |
| --- | --- |
| Schematic, PCB and footprint changes | Exact native KiCad revision with ERC, DRC, open counts, and schematic parity after zone refill |
| Module interface and published connector map | The native pads and nets, plus the exact connector manufacturer's mating drawing |
| Parts list and placement | The matching PCB source and fitted versus owner-install configuration |
| Per-layer copper, schematic PDF and routed-net CSV | The checksum-pinned PCB and its schematic |
| Populated STEP, Fusion model and dimensioned drawing | The same PCB revision, seated models, fastener axes and tolerance check |
| Manufacturing and fit evidence | Revision-matched archives, CAM inspection, bench validation and CAD clearance report |

Set module details, status and artifact paths in [module_specs.json](../tools/module_specs.json), then refresh the module packages.

```powershell
python -B tools/sync_module_packages.py
python -B tools/sync_module_packages.py --cad
```

The CAD form uses the installed KiCad CLI and its Python bindings. It regenerates schematic PDFs, individual copper plots, and route inventories for modules with a PCB. The route CSV is a CAD inventory. DRC and electrical timing or current qualification use separate evidence. The existing [Fusion refresh add-in](../mechanical/README.md#open-the-current-version-in-fusion) pins the model and SHA-256 manifest to the same repository commit.

## Module drawing sheets

Generate the SVG interface drawings from the module specs. Add the dimensioned front and back placement sheets using the KiCad Python interpreter.

~~~powershell
python -B tools/render_module_drawings.py
$kicadCli = (Get-Command kicad-cli).Source
$kicadPython = Join-Path (Split-Path -Parent $kicadCli) 'python.exe'
& $kicadPython -B tools/render_module_drawings.py --cad
~~~

Each PCB placement sheet includes the native board dimensions and source SHA-256. The interface sheets carry the current design status and show the specified functional path and contacts. GitHub Pages publishes these files from each module's `drawings` directory.

## Manufacturer materials

```powershell
python -B tools/sync_manufacturer.py --fetch
python -B tools/sync_manufacturer.py --fetch can34
```

The source register combines hand-checked manufacturer references with every exact URL provided in the module BOM. The download receipt includes bytes, SHA-256 and source URL, and distinguishes a drawing or datasheet from a general product page. Public Git contains the register and checksum receipts. Downloaded third-party documents remain in each module’s local `manufacturer/cache/` folder. If an exact MPN lacks a supplier drawing or CAD model, mark that record as outstanding and identify any dimensioned envelope used in Fusion.

## MCP and skills

Each module directory is a portable plugin with its own manifest, skill and bundled Python stdio server. Add the checkout as a local Codex marketplace when supported.

```powershell
codex plugin marketplace add .
```

The server exposes `module_info` and `module_ports` for the fixed local module record. Modules with CAN capture also expose `summarize_candump` for supplied compact-form logs. The runtime has no network or vehicle I/O, requires only Python 3.10 or later, and assumes no downstream driver or hardware enumerates until tested. Use a supplied synthetic log to confirm formatting and tool discovery.

```text
(123.000000001) can0 123#00FF
(123.000000002) can1 00000102##100
```

To run the CAN34 server directly, launch it from the repository root. The process listens for MCP JSON-RPC on stdin.

```powershell
python -B -u modules/can34/server/module_mcp.py
```

[MCP and CAD verification evidence](evidence/Expansion-Module-Verification.json) · [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins) · [Desktop MCP configuration](https://developers.openai.com/plugins/deploy/desktop-only#configure-a-local-mcp-server) · [MCP lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle)
