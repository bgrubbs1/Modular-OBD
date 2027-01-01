"""Open a hash-verified Modular OBD STEP from GitHub main in Fusion.

In Fusion, add this folder under Utilities > Scripts and Add-Ins, then run
Open Latest Modular OBD.
"""

import hashlib
import json
import re
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

REPOSITORY = "bgrubbs1/Modular-OBD"
MODELS = {
    "mated": "mechanical/Modular-OBD-R06-UNO-Q-Mated-Detail.step",
    "standalone": "mechanical/Modular-OBD-R06-Standalone-Detail.step",
    "exploded": "mechanical/Modular-OBD-R06-UNO-Q-Exploded-Detail.step",
    "expansion": "mechanical/Modular-OBD-R06-Expansion-Fit.step",
}


def open_url(url, accept):
    request = Request(url, headers={"Accept": accept, "User-Agent": "Modular-OBD-Fusion"})
    return urlopen(request, timeout=30)


def fetch_model(view, directory):
    """Return the local STEP and its immutable GitHub source and digest."""
    relative_path = MODELS[view]
    with open_url(f"https://api.github.com/repos/{REPOSITORY}/commits/main",
                  "application/vnd.github+json") as response:
        commit = json.load(response)["sha"]
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("GitHub returned an invalid commit ID.")

    raw_root = f"https://raw.githubusercontent.com/{REPOSITORY}/{commit}"
    with open_url(f"{raw_root}/SHA256SUMS.txt", "text/plain") as response:
        manifest = response.read().decode("utf-8")
    records = (line.split(maxsplit=1) for line in manifest.splitlines() if line.strip())
    matching = [digest for digest, path in records if path == relative_path]
    if len(matching) != 1 or not re.fullmatch(r"[0-9a-f]{64}", matching[0]):
        raise ValueError(f"Invalid or missing SHA-256 entry for {relative_path}.")

    model = directory / Path(relative_path).name
    digest = hashlib.sha256()
    with open_url(f"{raw_root}/{relative_path}", "application/octet-stream") as response:
        with model.open("wb") as output:
            while chunk := response.read(256 * 1024):
                output.write(chunk)
                digest.update(chunk)
    if digest.hexdigest() != matching[0]:
        raise ValueError("The STEP file SHA-256 does not match the public manifest.")

    return model, commit, f"https://github.com/{REPOSITORY}/blob/{commit}/{relative_path}", matching[0]


def run(_context):
    import adsk.core
    import adsk.fusion

    app = adsk.core.Application.get()
    ui = app.userInterface
    view, canceled = ui.inputBox("Choose mated, standalone, exploded, or expansion.",
                                "Open Latest Modular OBD", "mated")
    if canceled:
        return
    view = view.strip().casefold()
    if view not in MODELS:
        ui.messageBox("Enter mated, standalone, exploded, or expansion.")
        return

    with tempfile.TemporaryDirectory(prefix="modular-obd-") as work:
        try:
            model, commit, source, digest = fetch_model(view, Path(work))
        except (OSError, ValueError, KeyError) as error:
            ui.messageBox(f"Could not verify the GitHub model. {error}")
            return
        importer = app.importManager
        document = importer.importToNewDocument(importer.createSTEPImportOptions(str(model)))
        if document is None:
            ui.messageBox("Fusion could not open the verified STEP model.")
            return
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.attributes.add("Modular OBD", "source_commit", commit)
        design.attributes.add("Modular OBD", "source_url", source)
        design.attributes.add("Modular OBD", "source_sha256", digest)
        app.activeViewport.fit()
