"""Render the Modular OBD drawing sheets from the published module specs.

Usage: python -B tools/render_module_drawings.py
Run with KiCad's Python and --cad to also plot dimensioned front/back PCB views.
"""

import argparse
import csv
import hashlib
from html import escape
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from textwrap import wrap
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
WIDTH = 1200
SVG = "http://www.w3.org/2000/svg"
STYLE = """
text { fill: #22413c; font-family: "Segoe UI", Arial, sans-serif; font-size: 19px; }
.title { font-size: 34px; font-weight: 700; }
.subtitle { font-size: 19px; fill: #375b53; }
.section { font-size: 23px; font-weight: 700; }
.label { font-size: 18px; font-weight: 650; }
.note { font-size: 16px; fill: #42645c; }
.contact { font-size: 16px; font-family: Consolas, monospace; fill: #17534b; }
.dimension { font-size: 19px; font-weight: 650; fill: #17534b; }
.line { fill: none; stroke: #477269; stroke-width: 2; }
.signal { fill: none; stroke: #1d6a5a; stroke-width: 3; marker-end: url(#arrow); }
.dimline { fill: none; stroke: #477269; stroke-width: 1.5; marker-start: url(#arrow); marker-end: url(#arrow); }
.card { fill: #f0f7f4; stroke: #bbd0c8; stroke-width: 2; }
"""


def text(x, y, lines, style="", anchor="start", step=23):
    if isinstance(lines, str):
        lines = [lines]
    parts = [f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{style}">']
    for index, value in enumerate(lines):
        parts.append(f'<tspan x="{x}" dy="{step if index else 0}">{escape(value)}</tspan>')
    return "".join(parts) + "</text>"


def box(x, y, width, height):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="9" class="card"/>'


def line(x1, y1, x2, y2, style="line"):
    return f'<path d="M{x1} {y1} L{x2} {y2}" class="{style}"/>'


def sheet(module, label, height, contents):
    title = f'{module["title"]} · {label}'
    revision = module["revision"]
    status = module["status"].removeprefix("Interface drawing · ")
    subtitle = " · ".join(part for part in (label, revision if revision != "Interface" else "", status) if part)
    return "\n".join([
        f'<svg xmlns="{SVG}" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title description">',
        f'<title id="title">{escape(title)}</title>',
        f'<desc id="description">{escape(module["purpose"])}</desc>',
        f"<style>{STYLE}</style>",
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
        '<path d="M0 0 L10 5 L0 10 Z" fill="#477269"/></marker></defs>',
        f'<rect width="{WIDTH}" height="{height}" fill="#fff"/>',
        f'<rect width="{WIDTH}" height="8" fill="#1d6a5a"/>',
        text(42, 57, module["title"], "title"),
        text(42, 88, subtitle, "subtitle"),
        line(42, 109, WIDTH - 42, 109),
        *contents,
        "</svg>",
        "",
    ])


def flow_blocks(module, y):
    nodes = module["flow"]
    gap = 31
    block_width = (WIDTH - 84 - gap * (len(nodes) - 1)) / len(nodes)
    content = [text(42, y, "Functional path", "section")]
    y += 16
    for index, name in enumerate(nodes):
        x = 42 + index * (block_width + gap)
        labels = wrap(name, width=int((block_width - 24) / 10), break_long_words=False)
        content.append(box(x, y, block_width, 105))
        content.append(text(x + block_width / 2, y + 57 - 10 * (len(labels) - 1),
                            labels, "label", "middle", 20))
        if index + 1 < len(nodes):
            content.append(line(x + block_width + 4, y + 52, x + block_width + gap - 6, y + 52, "signal"))
    return content, y + 134


def contact_cards(module, y):
    content = [text(42, y, "External interfaces", "section")]
    y += 16
    ports = module["ports"]
    for start in range(0, len(ports), 2):
        columns = []
        for port in ports[start:start + 2]:
            role = wrap(port["role"], width=52, break_long_words=False)
            pins = "  ·  ".join(f"{pin} {net}" for pin, net in port["pins"].items())
            contacts = wrap(pins, width=51, break_long_words=False) if pins else []
            columns.append((port["name"], role, contacts))
        height = max(68 + 22 * len(role) + 19 * len(contacts) for _, role, contacts in columns)
        for index, (name, role, contacts) in enumerate(columns):
            x = 42 + index * 567
            content.extend([box(x, y, 548, height), text(x + 17, y + 29, name, "label"),
                            text(x + 17, y + 56, role, step=22)])
            if contacts:
                content.append(text(x + 17, y + 62 + 22 * len(role), contacts, "contact", step=19))
        y += height + 13
    return content, y


def harness_terminations(module, y):
    schedule = ROOT / module["artifacts"]["Wire schedule"]
    with schedule.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    content = [text(42, y, "Wire schedule · proposed terminations", "section")]
    y += 16
    content.append(box(42, y, 1116, 168))
    content.extend([text(64, y + 27, "Deutsch Type II", "label"),
                    text(1136, y + 27, "Isolated CAN field port", "label", "end")])
    for index, row in enumerate(item for item in rows if item["GHPosition"]):
        yy = y + 58 + 30 * index
        content.extend([
            text(64, yy, f"Cavity {row['DeutschCavity']}", "contact"),
            line(166, yy - 5, 359, yy - 5),
            text(600, yy, row["Function"], "label", "middle"),
            line(841, yy - 5, 1025, yy - 5),
            text(1136, yy, f"Pin {row['GHPosition']}", "contact", "end"),
        ])
    content.append(text(64, y + 152, "Confirm cavity A is diagnostic ground. Battery and shield cavities remain empty.", "note"))
    return content, y + 201


def interface_sheet(module):
    content, y = flow_blocks(module, 148)
    ports, y = contact_cards(module, y)
    content.extend(ports)
    if "Wire schedule" in module["artifacts"]:
        harness, y = harness_terminations(module, y + 15)
        content.extend(harness)
    checks = wrap(module["verification"][0], width=113, break_long_words=False)
    content.extend([text(42, y + 23, "Qualification status", "section"),
                    text(42, y + 54, checks, "note", step=21)])
    return sheet(module, "Interface drawing", y + 77 + len(checks) * 21, content)


def native_plot(cli, board, result, side):
    arguments = [
        str(cli), "pcb", "export", "svg", "--mode-single", "--fit-page-to-board",
        "--exclude-drawing-sheet", "--black-and-white", "--drill-shape-opt", "0",
        "--layers", f"{side}.Fab,Edge.Cuts", "--output", str(result),
        str(board),
    ]
    if side == "B":
        arguments.insert(4, "--mirror")
    subprocess.run(arguments, check=True, stdout=subprocess.PIPE, text=True)
    return ElementTree.fromstring(result.read_bytes())


def placement_sheet(module, cli):
    import pcbnew

    ElementTree.register_namespace("", SVG)
    source = ROOT / module["artifacts"]["Board file"]
    board = pcbnew.LoadBoard(str(source))
    outline = pcbnew.SHAPE_POLY_SET()
    if not board.GetBoardPolygonOutlines(outline, False, None, True):
        raise ValueError(f"Missing closed Edge.Cuts outline for {source}")
    bounds = outline.BBox()
    width = pcbnew.ToMM(bounds.GetWidth())
    height = pcbnew.ToMM(bounds.GetHeight())
    thickness = pcbnew.ToMM(board.GetDesignSettings().GetBoardThickness())
    if width <= 0 or height <= 0 or thickness <= 0:
        raise ValueError(f"Missing extents for {source}")
    content = [
        text(42, 149, f"{width:.2f} × {height:.2f} × {thickness:.2f} mm · {board.GetCopperLayerCount()} copper layers", "section"),
        text(42, 181, "Connector reference labels shown. Dimensions follow the Edge.Cuts centreline in mm.", "note"),
    ]

    with TemporaryDirectory(prefix="modular-obd-placement-") as directory:
        # Adjust plot lettering and line weight on a disposable copy.
        plot_board = Path(directory) / source.name
        for footprint in board.GetFootprints():
            footprint.Value().SetVisible(False)
            for graphic in footprint.GraphicalItems():
                if isinstance(graphic, pcbnew.PCB_TEXT):
                    graphic.SetVisible(False)
            reference = footprint.Reference()
            reference.SetVisible(footprint.GetReference().startswith("J"))
            reference.SetLayer(pcbnew.B_Fab if footprint.GetLayer() == pcbnew.B_Cu else pcbnew.F_Fab)
        for drawing in board.GetDrawings():
            if isinstance(drawing, pcbnew.PCB_SHAPE) and drawing.GetLayer() == pcbnew.Edge_Cuts:
                drawing.SetWidth(pcbnew.FromMM(0.18))
        pcbnew.SaveBoard(str(plot_board), board)

        for index, side in enumerate(("F", "B")):
            panel = 42 + index * 567
            content.append(box(panel, 209, 548, 480))
            content.append(text(panel + 20, 248, "Front placement" if side == "F" else "Back placement · underside view", "section"))
            plot = native_plot(cli, plot_board, Path(directory) / f"{side}.svg", side)
            _, _, native_width, native_height = map(float, plot.attrib["viewBox"].replace(",", " ").split())
            scale = min(455 / native_width, 333 / native_height)
            render_width, render_height = native_width * scale, native_height * scale
            x = panel + 290 - render_width / 2
            y = 472 - render_height / 2
            plot.set("width", str(render_width))
            plot.set("height", str(render_height))
            plot.set("x", str(x))
            plot.set("y", str(y))
            native = ElementTree.tostring(plot, encoding="unicode")
            content.append("\n".join(row.rstrip() for row in native.splitlines()))
            if side == "F":
                content.extend([
                    line(x, y - 21, x + render_width, y - 21, "dimline"),
                    text(x + render_width / 2, y - 31, f"{width:.2f}", "dimension", "middle"),
                    line(x - 16, y, x - 16, y + render_height, "dimline"),
                    f'<g transform="rotate(-90 {x - 26} {y + render_height / 2})">'
                    + text(x - 26, y + render_height / 2, f"{height:.2f}", "dimension", "middle") + "</g>",
                ])
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    content.append(text(42, 734, f"PCB SHA-256 {digest}", "contact"))
    return sheet(module, "PCB placement drawing", 765, content), (width, height, thickness)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cad", action="store_true", help="also regenerate dimensioned PCB placement drawings")
    args = parser.parse_args()
    cli = shutil.which("kicad-cli") if args.cad else None
    if args.cad and not cli:
        parser.error("KiCad CLI must be on PATH with --cad")
    modules = json.loads((ROOT / "tools/module_specs.json").read_text(encoding="utf-8"))
    for module in modules:
        folder = ROOT / "modules" / module["id"] / "drawings"
        (folder / "interface-sheet.svg").write_text(interface_sheet(module), encoding="utf-8", newline="\n")
        if cli and module["artifacts"].get("Board file"):
            drawing, dimensions = placement_sheet(module, cli)
            (folder / "pcb-placement.svg").write_text(drawing, encoding="utf-8", newline="\n")
            print(f'{module["id"]}: ' + " × ".join(f"{value:.2f}" for value in dimensions) + " mm")
    print(f"Rendered {len(modules)} module interface sheets")


if __name__ == "__main__":
    main()
