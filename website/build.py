"""Build the Modular OBD GitHub Pages site from the current checkout.

Usage: python website/build.py --output modular-obd-pages-preview
"""

import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import posixpath
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, urlopen


WEBSITE = Path(__file__).resolve().parent
ROOT = WEBSITE.parent
REPOSITORY = "https://github.com/bgrubbs1/Modular-OBD"
SOFTWARE_REPOSITORY = "https://github.com/bgrubbs1/Modular-OBD-Software"
WINDOWS_ARCHIVE = "Modular-OBD-USB-Capture-Windows.zip"
KNOWN_TAG = "v0.2.0"
MARKDOWN_LINK = re.compile(r"(?<=\]\()([^\s()]+)(?=\))")

BOM_SOURCES = {
    "R06A carrier · full design": "hardware/R06A/R06A-BOM.csv",
    "R06A carrier · factory population": "manufacturing/R06A/R06A-Factory-BOM.csv",
    "R06B stack companion · full design": "hardware/R06B/R06B-BOM.csv",
    "R06B stack companion · factory population": "manufacturing/R06B/R06B-Factory-BOM.csv",
    "CAN34-R02 · isolated CAN FD expansion": "hardware/expansion/CAN34-R02/CAN34-R02-BOM.csv",
    "AUX5-R01 · regulated 5 V distribution": "hardware/expansion/AUX5-R01/AUX5-R01-BOM.csv",
    "J1850-RX-R01 · bench receive fixture": "hardware/expansion/J1850-RX-R01/J1850-RX-R01-BOM.csv",
    "J1708-RX-R01 · bench receive fixture": "hardware/expansion/J1708-RX-R01/J1708-RX-R01-BOM.csv",
    "J1939 Type II · harness": "hardware/expansion/Truck-Type2-R01/Truck-Type2-R01-BOM.csv",
}

CAD_RENDERS = {
    "Standalone R06": "modular-obd-r06-standalone.png",
    "R06 mated to the official Arduino UNO Q": "modular-obd-r06-mated.png",
    "Exploded assembly with UNO Q, R06A, R06B, and mounting hardware": "modular-obd-r06-exploded.png",
}


def select_release(refresh):
    if refresh:
        endpoint = "https://api.github.com/repos/bgrubbs1/Modular-OBD-Software/releases?per_page=12"
        request = Request(endpoint, headers={"User-Agent": "Modular-OBD-Pages"})
        try:
            with urlopen(request, timeout=8) as response:
                releases = json.load(response)
            for release in releases:
                tag = release["tag_name"]
                if release["draft"] or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?", tag):
                    continue
                url = f"{SOFTWARE_REPOSITORY}/releases/download/{tag}/{WINDOWS_ARCHIVE}"
                if any(asset["browser_download_url"] == url for asset in release["assets"]):
                    return tag, url
        except (OSError, ValueError, TypeError, KeyError) as error:
            print(f"Using the verified software release because the public lookup failed: {error}", file=sys.stderr)
    return KNOWN_TAG, f"{SOFTWARE_REPOSITORY}/releases/download/{KNOWN_TAG}/{WINDOWS_ARCHIVE}"


def rewrite_links(markdown, source, destination, destinations, revision):
    def replace(match):
        link = urlsplit(match[0])
        if link.scheme or link.netloc or not link.path:
            return match[0]

        path = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(link.path)))
        location = (ROOT / path).resolve()
        if not location.is_relative_to(ROOT) or not location.exists():
            raise ValueError(f"{source} has an unresolved link to {link.path}")

        mapped = destinations.get(path)
        if mapped is None and location.is_dir():
            mapped = destinations.get(posixpath.join(path, "README.md"))
        fragment = link.fragment
        if mapped is not None:
            target, _, anchor = mapped.partition("#")
            fragment = fragment or anchor
            url = "" if target == destination and fragment else posixpath.relpath(target, posixpath.dirname(destination) or ".")
        else:
            view = "tree" if location.is_dir() else "blob"
            url = f"{REPOSITORY}/{view}/{revision}/{quote(path)}"
        if link.query:
            url += "?" + link.query
        if fragment:
            url += "#" + fragment
        return url

    return MARKDOWN_LINK.sub(replace, markdown)


def module_catalogue(modules, revision):
    groups = {
        "M0 base boards": [],
        "Routed expansions": [],
        "Vehicle harnesses": [],
        "Planned interfaces": [],
    }
    for module in modules:
        slug = module["id"]
        if slug in {"r06a", "r06b"}:
            group = "M0 base boards"
        elif module["artifacts"].get("Board file"):
            group = "Routed expansions"
        elif "harness" in module["kind"].lower():
            group = "Vehicle harnesses"
        else:
            group = "Planned interfaces"
        groups[group].append(module)

    lines = [
        "# Module drawings",
        "",
        f"These {len(modules)} engineering entries cover individual PCBs, harnesses, and interface studies. [See the five GrubBUS block families](../index.md#the-physical-roadmap).",
        "",
        f"[System logic and setup](logic.md) · [Choose a configuration](choose.md) · [GitHub files and branches]({REPOSITORY}/tree/{revision}/modules)",
        "",
    ]
    for group, entries in groups.items():
        if not entries:
            continue
        lines.extend([f"## {group}", "", '<div class="module-gallery" markdown="1">', ""])
        for module in entries:
            slug = module["id"]
            title = module["title"]
            drawing = "pcb-placement.svg" if module["artifacts"].get("Board file") else "interface-sheet.svg"
            image = f"../files/modules/{slug}/{drawing}"
            lines.extend([
                '<div class="module-tile" markdown="1">',
                "",
                f"[![{title} drawing]({image}){{ loading=lazy }}]({image})",
                "",
                f"[**{title}**](boards/{slug}.md)",
                "",
                f'{module["revision"]} · {module["status"]}',
                "",
                f'[How to use](boards/{slug}.md#how-to-use){{ aria-label="How to use {title}" }}',
                "",
                "</div>",
                "",
            ])
        lines.extend(["</div>", ""])
    return "\n".join(lines)


def module_drawing_section(module, names):
    slug = module["id"]
    title = module["title"]
    relative = f"../../files/modules/{slug}"
    lines = ["## Drawings", ""]
    if "pcb-placement.svg" in names:
        placement = f"{relative}/pcb-placement.svg"
        lines.extend([
            f"[![Dimensioned front and back placement for {title}]({placement}){{ .module-plate }}]({placement})",
            "",
            f"[Full-size placement SVG]({placement}) · [Schematic PDF]({relative}/schematic.pdf) · "
            f"[Routed-net CSV]({relative}/routed-nets.csv)",
            "",
            "### PCB copper",
            "",
        ])
        copper_links = {
            "copper-f-cu.svg": "Front",
            "copper-in1-cu.svg": "Inner 1",
            "copper-in2-cu.svg": "Inner 2",
            "copper-b-cu.svg": "Back",
        }
        lines.extend([
            " · ".join(f"[{label}]({relative}/{name})" for name, label in copper_links.items() if name in names),
            "",
            "### Interface sheet",
            "",
        ])
    interface = f"{relative}/interface-sheet.svg"
    lines.extend([
        f"[![Interface and connector drawing for {title}]({interface}){{ .module-plate }}]({interface})",
        "",
        f"[Full-size interface SVG]({interface}) · [Port details and checks](../interfaces/{slug}.md)",
        "",
    ])
    if wire_schedule := module["artifacts"].get("Wire schedule"):
        lines.extend([f"[Download wire schedule CSV]({relative}/{Path(wire_schedule).name})", ""])
    return "\n".join(lines)


def assemble_source(staging, revision, release):
    receipts = sorted(
        directory for directory in (ROOT / "docs/evidence").glob("kicad-recheck-*")
        if (directory / "README.md").is_file() and (directory / "manifest.json").is_file()
    )
    evidence = receipts[-1]
    evidence_path = evidence.relative_to(ROOT).as_posix()
    pages = {
        "docs/choose-a-module.md": "modules/choose.md",
        "docs/module-logic.md": "modules/logic.md",
        "modules/README.md": "modules/index.md",
        "mechanical/README.md": "hardware/cad.md",
        "docs/assembly.md": "hardware/assembly.md",
        "manufacturing/README.md": "hardware/manufacturing.md",
        "LICENSE.md": "hardware/licenses.md",
        f"{evidence_path}/README.md": "verification/kicad.md",
        "docs/verification.md": "verification/base.md",
        "docs/four-channel-bench.md": "verification/bench.md",
    }
    modules = json.loads((ROOT / "tools/module_specs.json").read_text(encoding="utf-8"))
    by_id = {module["id"]: module for module in modules}
    for slug in by_id:
        pages[f"modules/{slug}/README.md"] = f"modules/boards/{slug}.md"
        pages[f"modules/{slug}/drawings/interface.md"] = f"modules/interfaces/{slug}.md"

    assets = {f"media/{name}": f"media/{name}" for name in CAD_RENDERS.values()}
    assets["media/grubbus-mark.png"] = "media/grubbus-mark.png"
    assets["docs/fixtures/modular-obd-example.log"] = "files/examples/modular-obd-example.log"
    assets.update({path: f"files/bom/{Path(path).name}" for path in BOM_SOURCES.values()})
    assets.update({
        item.relative_to(ROOT).as_posix(): f"files/kicad/{item.name}"
        for item in evidence.glob("*.json")
    })
    drawing_assets = {}
    for slug, module in by_id.items():
        directory = ROOT / "modules" / slug / "drawings"
        names = {"interface-sheet.svg"}
        if board := module["artifacts"].get("Board file"):
            placement = directory / "pcb-placement.svg"
            board_hash = sha256((ROOT / board).read_bytes()).hexdigest()
            if not placement.is_file() or board_hash not in placement.read_text(encoding="utf-8"):
                raise ValueError(f"{slug} placement needs to be regenerated from its current PCB")
            names.update({"pcb-placement.svg", "schematic.pdf", "routed-nets.csv", "copper-f-cu.svg", "copper-b-cu.svg"})
            names.update(item.name for item in directory.glob("copper-in*-cu.svg"))
        drawing_assets[slug] = names
        assets.update({
            f"modules/{slug}/drawings/{name}": f"files/modules/{slug}/{name}" for name in names
        })
        if source := module["artifacts"].get("Wire schedule"):
            assets[source] = f"files/modules/{slug}/{Path(source).name}"
    guides = {f"modules/{slug}/USE.md": f"modules/boards/{slug}.md#how-to-use" for slug in by_id}
    destinations = pages | assets | guides

    for source, destination in assets.items():
        target = staging / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / source, target)

    for source, destination in pages.items():
        original = (ROOT / source).read_text(encoding="utf-8")
        content = rewrite_links(original, source, destination, destinations, revision)
        if destination == "modules/index.md":
            content = module_catalogue(modules, revision)
        elif destination.startswith("modules/boards/"):
            slug = Path(destination).stem
            introduction, separator, details = content.partition("## Circuit and routing\n")
            section = module_drawing_section(by_id[slug], drawing_assets[slug])
            guide_source = f"modules/{slug}/USE.md"
            guide = (ROOT / guide_source).read_text(encoding="utf-8").removeprefix("# How to use\n")
            guide = rewrite_links(guide, guide_source, destination, destinations, revision)
            content = f"{introduction.rstrip()}\n\n{section}\n## How to use\n\n{guide.strip()}\n\n{separator}{details}"
        elif destination == "hardware/cad.md":
            cards = "\n</div>\n<div markdown=\"1\">\n\n".join(
                f'[![{label}](../media/{name}){{ loading=lazy }}](../media/{name})\n\n{label}'
                for label, name in CAD_RENDERS.items()
            )
            heading, _, details = content.partition("\n")
            content = f'{heading}\n\n<div class="cad-gallery" markdown="1">\n<div markdown="1">\n\n{cards}\n\n</div>\n</div>\n{details}'
        target = staging / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")

    rows = [
        "# Bills of materials",
        "",
        "The design CSVs include the schematic parts. The R06A factory CSV excludes U1 and J8 for the quoted population.",
        "",
        "| Board or harness | CSV | Part rows |",
        "| --- | --- | ---: |",
    ]
    for label, source in BOM_SOURCES.items():
        with (ROOT / source).open(encoding="utf-8-sig", newline="") as file:
            count = sum(1 for row in csv.DictReader(file) if any(row.values()))
        rows.append(f"| {label} | [Download {Path(source).name}](../{assets[source]}) | {count} |")
    rows.extend(["", "[Assembly and fabrication options](manufacturing.md) · [Module catalogue](../modules/index.md)", ""])
    (staging / "hardware/boms.md").write_text("\n".join(rows), encoding="utf-8", newline="\n")

    tag, download = release
    variables = {
        "{{SOURCE_URL}}": REPOSITORY,
        "{{REVISION}}": revision,
        "{{SHORT_REVISION}}": revision[:7],
        "{{MODULE_ENTRY_COUNT}}": str(len(modules)),
        "{{SOFTWARE_TAG}}": tag,
        "{{SOFTWARE_DOWNLOAD}}": download,
    }
    for original, destination in {"index.md": "index.md", "software.md": "software/index.md"}.items():
        content = (WEBSITE / "pages" / original).read_text(encoding="utf-8")
        for key, value in variables.items():
            content = content.replace(key, value)
        target = staging / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")

    (staging / "stylesheets").mkdir()
    shutil.copyfile(WEBSITE / "stylesheets/modular.css", staging / "stylesheets/modular.css")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="path for a new site directory")
    parser.add_argument("--refresh-software", action="store_true", help="read the current public Windows release")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        parser.error("Choose a new output directory")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()

    with TemporaryDirectory(prefix="modular-obd-pages-") as temporary:
        workspace = Path(temporary)
        stage = workspace / "docs"
        stage.mkdir()
        assemble_source(stage, revision, select_release(args.refresh_software))
        shutil.copyfile(WEBSITE / "zensical.toml", workspace / "zensical.toml")
        subprocess.run([sys.executable, "-m", "zensical", "build", "--strict"], cwd=workspace, check=True)
        shutil.copytree(workspace / "site", output)
    print(f"Documentation built at {output}")


if __name__ == "__main__":
    main()
