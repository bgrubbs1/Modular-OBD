"""Build per-module source registers and optionally fetch local manufacturer copies.

Usage: python tools/sync_manufacturer.py --fetch
Without --fetch, build indexes from the exact BOM links and cached receipts.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile

from sync_module_packages import ROOT, SPEC, write, write_json


FILE_LIMIT = 26 * 1024 * 1024
RECEIPT_NAME = "coverage.json"


def bom_entries(module):
    for heading, relative in module["artifacts"].items():
        if "BOM" not in heading:
            continue
        with (ROOT / relative).open(newline="", encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                ref = row.get("Ref") or row.get("Item")
                mpn = row.get("MPN") or row.get("Manufacturer Part Number") or row.get("MPN or specification")
                if ref and mpn:
                    yield ref, mpn.strip(), (row.get("Source") or "").strip()


def collect(module):
    index = {}
    for src in module["sources"]:
        index[src["url"]] = {**src, "bom_refs": []}
    rows = list(bom_entries(module))
    for ref, mpn, url in rows:
        if not url.startswith("https://"):
            continue
        if url not in index:
            tag = "bom-" + hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]
            index[url] = {"id": tag, "title": mpn, "url": url, "appliesTo": "", "bom_refs": []}
        index[url]["bom_refs"].append(f"{ref} {mpn}")
    return index, rows


def identify(data, url, content_type):
    sample = data[:4096].lstrip()
    if sample[:5] == b"%PDF-":
        return "pdf"
    if sample.startswith(b"ISO-10303-21;"):
        return "step"
    if sample.startswith(b"PK\x03\x04"):
        with ZipFile(BytesIO(data)) as archive:
            if not archive.infolist():
                raise ValueError("empty archive")
            if any(item.file_size > 256 * 1024 * 1024 for item in archive.infolist()):
                raise ValueError("unexpected archive expansion")
        return "zip"
    if content_type in {"application/xml", "text/xml"} and sample.startswith(b"<"):
        return "xml"
    suffix = Path(unquote(urlsplit(url).path)).suffix.lower()
    if "html" in content_type or sample.lower().startswith((b"<!doctype html", b"<html")):
        head = data[:32000].lower()
        blocked = any(key in head for key in (
            b"<title>access denied", b"<title>just a moment", b"<title>attention required",
            b"<title>request rejected", b"<title>page not found",
            b"<title>404", b"<title>403", b"checking your browser before accessing",
        ))
        if blocked:
            raise ValueError("supplier denied automated retrieval")
        if suffix in {".pdf", ".zip", ".step", ".stp"}:
            raise ValueError("supplier served a page instead of the document")
        return "html"
    raise ValueError(f"unrecognized manufacturer response ({content_type})")


def download(url):
    try:
        request = Request(url, headers={"User-Agent": "Modular-OBD/1.0 (manufacturer document retrieval)"})
        with urlopen(request, timeout=12) as response:
            if urlsplit(response.url).scheme != "https":
                raise ValueError("document redirected away from HTTPS")
            data = response.read(FILE_LIMIT + 1)
            mime = response.headers.get_content_type()
            final = response.url
        if not data or len(data) > FILE_LIMIT:
            raise ValueError("empty or exceeds local document size limit")
        kind = identify(data, url, mime)
        return data, {
            "status": "cached product page" if kind == "html" else "cached document",
            "content_type": mime,
            "kind": kind,
            "source": final,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
    except HTTPError as exc:
        return None, {"status": f"HTTP {exc.code} · supplier link retained"}
    except (URLError, TimeoutError, ValueError, OSError, BadZipFile) as exc:
        message = str(exc).replace("\n", " ")[:170]
        return None, {"status": f"Supplier link retained · {message}"}


def prior_receipts(folder, sources, refresh):
    if refresh or not (folder / RECEIPT_NAME).exists():
        return {}
    records = json.loads((folder / RECEIPT_NAME).read_text(encoding="utf-8"))
    output = {}
    for url, receipt in records.items():
        if url not in sources or not receipt.get("file"):
            continue
        candidate = (folder / receipt["file"]).resolve()
        if candidate.parent != folder / "cache" or not candidate.is_file():
            continue
        data = candidate.read_bytes()
        if hashlib.sha256(data).hexdigest() == receipt.get("sha256"):
            output[url] = receipt
    return output


def save_module(module, folder, sources, rows, current, fetched):
    output = {}
    for url, src in sources.items():
        if url in current:
            output[url] = current[url]
        elif url in fetched:
            data, evidence = fetched[url]
            receipt = evidence.copy()
            if data is not None:
                receipt["file"] = "cache/" + src["id"] + "." + receipt["kind"]
                target = folder / receipt["file"]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            output[url] = receipt
        else:
            output[url] = {"status": "Supplier link indexed"}
    write_json(folder / RECEIPT_NAME, output)
    lines = [
        f"# {module['title']} manufacturer materials",
        "",
        f"Revision **{module['revision']}**. Source pages and exact BOM document links are listed below.",
        "PDFs, CAD archives, and product page snapshots downloaded from public supplier endpoints are retained in the local 'cache/' folder. The receipt records the content type, bytes, origin and SHA-256 for each retrieved file.",
        "",
        "## Source register",
        "",
        "| Document or product page | Applies to | Local result |",
        "| --- | --- | --- |",
    ]
    for url, src in sources.items():
        refs = src["appliesTo"] or ", ".join(src["bom_refs"])
        receipt = output[url]
        local = f"'{receipt['file']}'" if receipt.get("file") else receipt["status"]
        lines.append(f"| [{src['title']}]({url}) | {refs.replace('|', '/')} | {local.replace('|', '/')} |")
    lines.extend(["", "[Download receipt](coverage.json) · [Refresh documentation](../../../docs/module-development.md#manufacturer-materials)", ""])
    if rows:
        target = folder / "bom-sources.csv"
        with target.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("ref", "part_number_or_specification", "exact_source_url", "status"))
            for ref, mpn, url in rows:
                writer.writerow((ref, mpn, url, output.get(url, {}).get("status", "No exact URL in this BOM")))
        gaps = sum(1 for _, _, url in rows if url not in sources)
        lines.extend([
            f"The BOM has {len(rows)} referenced placement or harness rows. {gaps} have no exact source URL in the native BOM. [Per-row sourcing coverage](bom-sources.csv)",
            "",
        ])
    docs = sum(row["status"] == "cached document" for row in output.values())
    pages = sum(row["status"] == "cached product page" for row in output.values())
    print(f"{module['id']}: {docs} documents, {pages} product pages, {len(output) - docs - pages} source-only entries")
    write(folder / "README.md", "\n".join(lines).replace("'cache/'", "\x60cache/\x60").replace(" 'cache/", " \x60cache/").replace(".html' ", ".html\x60 ").replace(".pdf' ", ".pdf\x60 ").replace(".zip' ", ".zip\x60 ").replace(".step' ", ".step\x60 ").replace(".xml' ", ".xml\x60 "))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="Download public sources into each local module folder")
    parser.add_argument("--refresh", action="store_true", help="Re-download cached copies with --fetch")
    parser.add_argument("module_ids", nargs="*")
    args = parser.parse_args()
    if args.refresh and not args.fetch:
        parser.error("--refresh requires --fetch")
    index = json.loads(SPEC.read_text(encoding="utf-8"))
    if requested := set(args.module_ids):
        if unknown := requested - {item["id"] for item in index}:
            parser.error(f"Unknown modules: {', '.join(sorted(unknown))}")
        index = [module for module in index if module["id"] in requested]
    entries = []
    needs = set()
    for module in index:
        folder = (ROOT / "modules" / module["id"] / "manufacturer").resolve()
        folder.mkdir(parents=True, exist_ok=True)
        sources, rows = collect(module)
        current = prior_receipts(folder, sources, args.refresh)
        needs.update(set(sources) - set(current))
        entries.append((module, folder, sources, rows, current))
    fetched = {}
    if args.fetch:
        ordered = sorted(needs)
        with ThreadPoolExecutor(max_workers=8) as executor:
            fetched = dict(zip(ordered, executor.map(download, ordered)))
    for entry in entries:
        save_module(*entry, fetched)


if __name__ == "__main__":
    main()
