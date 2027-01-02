"""Refresh module documentation, drawings, and portable local plugins.

Usage: python tools/sync_module_packages.py
Use --cad with an installed KiCad 10 CLI and its sibling python.exe to update
schematic PDFs, copper SVGs and route tables from the current board files.
"""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess

from render_module_drawings import interface_sheet


ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/bgrubbs1/Modular-OBD"
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/"
SPEC = Path(__file__).with_name("module_specs.json")
ENGINE = Path(__file__).with_name("module_mcp.py")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_json(path, data):
    write(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def link(path, prefix="../../"):
    return prefix + path


def plugin_name(module):
    return f"modular-obd-{module['id']}"


def ports_table(ports):
    lines = ["| Port | Role | Contacts |", "| --- | --- | --- |"]
    for port in ports:
        pins = ", ".join(f"{pin} {net}" for pin, net in port["pins"].items())
        lines.append(f"| {port['name']} | {port['role']} | {pins or 'See circuit and verification'} |")
    return lines


def drawings(module, folder, cad):
    figures = folder / "drawings"
    write(figures / "interface-sheet.svg", interface_sheet(module))
    nodes = [f'    N{i}["{name.replace(chr(34), chr(39))}"]' for i, name in enumerate(module["flow"])]
    for i in range(1, len(module["flow"])):
        nodes.append(f"    N{i - 1} --> N{i}")
    lines = [
        f"# {module['title']} interface drawing",
        "",
        f"Revision **{module['revision']}**. Status **{module['status']}**.",
        "",
        "[![Module interface drawing](interface-sheet.svg)](interface-sheet.svg)",
        "",
        "'''mermaid",
        "flowchart LR",
        *nodes,
        "'''",
        "",
        *ports_table(module["ports"]),
        "",
        "## Mechanical and electrical checks",
        "",
        *(f"- {item}" for item in module["verification"]),
        "",
    ]
    if board := module["artifacts"].get("Board file"):
        native = Path(board)
        layers = ["F.Cu", "B.Cu"]
        if module["id"] in {"r06a", "can34"}:
            layers[1:1] = ["In1.Cu", "In2.Cu"]
        lines.extend([
            "## KiCad drawings",
            "",
            f"- [Native PCB](../../../{native.as_posix()})",
            "- [Dimensioned front and back placement](pcb-placement.svg)",
            "- [Schematic PDF](schematic.pdf)",
            "- [Net, pad, route width, layer and via inventory](routed-nets.csv)",
            *[f"- [{layer} copper](copper-{layer.lower().replace('.', '-')}.svg)" for layer in layers],
            "",
            "Each copper plot includes the board outline. The CSV uses native pad names and reports track lengths by layer. Length totals include branches and exclude vias and planes. These drawings describe the source PCB identified by the SHA-256 column.",
            "",
        ])
        if cad:
            export_drawings(cad, native, figures, layers)
    elif module["kind"] == "Harness":
        lines.extend(["- [Wire schedule](../../../" + module["artifacts"]["Wire schedule"] + ")", ""])
    else:
        lines.extend(["The drawing defines signal flow and interface constraints. PCB routing and fabrication data are pending. The M0 mounting drawing remains the integration reference.", "", "- [M0 mounting and service access](../../../mechanical/Modular-OBD-R06-Fit-Drawings.pdf)", ""])
    write(figures / "interface.md", "\n".join(lines).replace("'''", chr(96) * 3))


def export_drawings(cli, native, figures, layers):
    figures.mkdir(parents=True, exist_ok=True)
    py = cli.with_name("python.exe" if cli.suffix.lower() == ".exe" else "python3")
    route_python = str(py) if py.is_file() else "python3"
    commands = [
        [str(cli), "sch", "export", "pdf", "--exclude-pdf-metadata",
         "-o", str(figures / "schematic.pdf"), str(native.with_suffix(".kicad_sch"))],
        [route_python, str(ROOT / "tools/read_pcb_routes.py"), str(native),
         str(figures / "routed-nets.csv")],
    ]
    for layer in layers:
        name = f"copper-{layer.lower().replace('.', '-')}.svg"
        commands.append([
            str(cli), "pcb", "export", "svg", "--mode-single", "--fit-page-to-board",
            "--exclude-drawing-sheet", "-l", f"{layer},Edge.Cuts", "-o",
            str(figures / name), str(native),
        ])
    for command in commands:
        subprocess.run(command, cwd=ROOT, check=True)


def module_readme(module, folder):
    slug = module["id"]
    use_link = "[How to use](USE.md) · " if (folder / "USE.md").is_file() else ""
    lines = [
        f"# {module['title']}",
        "",
        f"**{module['revision']}** · {module['kind']} · {module['status']}",
        "",
        module["purpose"],
        "",
        f"{use_link}[Interface and routing drawings](drawings/interface.md) · "
        "[Manufacturer sources](manufacturer/README.md) · [MCP plugin](plugin.json) · "
        f"[Skill](skills/{plugin_name(module)}/SKILL.md) · "
        f"[Development branch]({REPO}/tree/module/{slug}/modules/{slug})",
        "",
        "## Circuit and routing",
        "",
    ]
    for item in module["details"]:
        lines.extend([item, ""])
    lines.extend(["## Verification", "", *(f"- {item}" for item in module["verification"]), ""])
    if module["artifacts"]:
        lines.extend([
            "## Design files",
            "",
            *[f"- [{label}]({link(path)})" for label, path in module["artifacts"].items()],
            "",
        ])
    write(folder / "README.md", "\n".join(lines))


def write_plugin(module, folder):
    name = plugin_name(module)
    description = f"Offline documentation and evidence tools for {module['title']}."
    server = {
        "type": "stdio",
        "command": "python",
        "args": ["-B", "-u", "${PLUGIN_ROOT}/server/module_mcp.py",
                 "--module", "${PLUGIN_ROOT}/module.json"],
        "cwd": "${PLUGIN_ROOT}",
    }
    write_json(folder / "plugin.json", {
        "$schema": SCHEMA + "plugin.schema.json",
        "name": name,
        "version": "0.1.0",
        "description": description,
        "repository": REPO,
        "extensions": {"com.openai": {"requires_local_executor": True}},
    })
    write_json(folder / "mcp.json", {
        "$schema": SCHEMA + "mcp.schema.json",
        "mcpServers": {name: server},
    })
    # Codex's legacy marketplace loader recognizes these paths on older clients.
    legacy = {**server, "args": ["-B", "-u", "server/module_mcp.py"], "cwd": "."}
    write_json(folder / ".mcp.json", {"mcpServers": {name: legacy}})
    write_json(folder / ".codex-plugin" / "plugin.json", {
        "name": name,
        "version": "0.1.0",
        "description": description,
        "skills": "./skills",
        "mcpServers": "./.mcp.json",
        "repository": REPO,
        "interface": {"displayName": f"Modular OBD · {module['title']}", "category": "Developer Tools"},
    })
    fields = ("id", "title", "revision", "kind", "status", "purpose", "capabilities", "ports", "artifacts")
    metadata = {field: module[field] for field in fields}
    metadata["limitations"] = module["verification"]
    write_json(folder / "module.json", metadata)
    binary = folder / "server" / ENGINE.name
    binary.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ENGINE, binary)
    skill = folder / "skills" / name / "SKILL.md"
    lines = [
        "---",
        f"name: {name}",
        f"description: {json.dumps('Review ' + module['title'] + ' design and offline evidence. Use for its revision, connectors, drawings, BOM, or bench checks.', ensure_ascii=False)}",
        "---",
        "",
        f"# {module['title']}",
        "",
        "1. Call the module's 'module_info' and 'module_ports' tools for revision, evidence, and connector names.",
        "2. Resolve artifact paths in the Modular OBD repository. Read the module README and interface drawing before drawing conclusions.",
        "3. State CAD checks, fixture measurements, and vehicle qualification separately. Use the board's verification section for the required bench checks.",
    ]
    if "can-capture" in module["capabilities"]:
        lines.append("4. For an existing compact 'candump' log pasted by the operator, use 'summarize_candump'. Report recorded counts and the capture interval. Treat upstream loss as unknown without independent generator counts.")
    lines.extend(["", "The runtime accepts local metadata and supplied text. Use saved or synthetic records for analysis.", ""])
    write(skill, "\n".join(lines).replace("'module_info'", "\x60module_info\x60").replace("'module_ports'", "\x60module_ports\x60").replace("'summarize_candump'", "\x60summarize_candump\x60").replace("'candump'", "\x60candump\x60"))


def write_index(modules):
    lines = [
        "# Module catalogue",
        "",
        "Each branch starts from the same checked release. The main branch indexes all modules with their current documented maturity.",
        "",
        "| Module | Revision and status | Drawings | Manufacturer sources | Git branch |",
        "| --- | --- | --- | --- | --- |",
    ]
    for item in modules:
        slug = item["id"]
        lines.append(
            f"| [{item['title']}]({slug}/README.md) | {item['revision']} · {item['status']} | "
            f"[Drawings]({slug}/drawings/interface.md) | [Sources]({slug}/manufacturer/README.md) | "
            f"[module/{slug}]({REPO}/tree/module/{slug}/modules/{slug}) |"
        )
    lines.extend(["", "[Module development and MCP tools](../docs/module-development.md)", ""])
    write(ROOT / "modules" / "README.md", "\n".join(lines))
    write_json(ROOT / ".agents/plugins/marketplace.json", {
        "name": "modular-obd",
        "interface": {"displayName": "Modular OBD"},
        "plugins": [{
            "name": plugin_name(item),
            "source": {"source": "local", "path": f"./modules/{item['id']}"},
            "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
            "category": "Developer Tools",
        } for item in modules],
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cad", action="store_true")
    args = parser.parse_args()
    executable = shutil.which("kicad-cli") if args.cad else None
    if args.cad and not executable:
        parser.error("KiCad CLI must be on PATH with --cad")
    modules = json.loads(SPEC.read_text(encoding="utf-8"))
    identifiers = set()
    for entry in modules:
        slug = entry["id"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in identifiers:
            raise ValueError(f"Invalid or duplicated module identifier: {slug}")
        identifiers.add(slug)
        folder = ROOT / "modules" / slug
        for path in entry["artifacts"].values():
            if not (ROOT / path).exists():
                raise FileNotFoundError(path)
        module_readme(entry, folder)
        drawings(entry, folder, Path(executable) if executable else None)
        write_plugin(entry, folder)
    write_index(modules)
    print(f"Updated {len(modules)} module packages")


if __name__ == "__main__":
    main()
