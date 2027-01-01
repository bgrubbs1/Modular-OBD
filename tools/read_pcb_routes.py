"""Export pad, trace, via, and plane inventory from one exact KiCad PCB.

Usage with KiCad's Python: python tools/read_pcb_routes.py DESIGN.kicad_pcb modules/can34/drawings/routed-nets.csv
"""

import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path

import pcbnew as pcb


def copper_layer_names(board, layer_set):
    return " ".join(
        board.GetLayerName(layer) for layer in layer_set.Seq()
        if pcb.IsCopperLayer(layer)
    )


def new_net():
    return {
        "pads": set(),
        "layers": set(),
        "segments": 0,
        "vias": 0,
        "trace_lengths": defaultdict(float),
        "trace_widths": defaultdict(set),
        "zone_layers": set(),
    }


def inspect(board):
    nets = defaultdict(new_net)
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            net = pad.GetNetname()
            if net:
                item = nets[net]
                item["pads"].add(f"{footprint.GetReference()}.{pad.GetNumber()}")
                item["layers"].update(copper_layer_names(board, pad.GetLayerSet()).split())
    for track in board.GetTracks():
        net = track.GetNetname()
        if not net:
            net = "(unassigned copper)"
        item = nets[net]
        if isinstance(track, pcb.PCB_VIA):
            item["vias"] += 1
        else:
            layer = board.GetLayerName(track.GetLayer())
            item["segments"] += 1
            item["trace_lengths"][layer] += pcb.ToMM(track.GetLength())
            item["trace_widths"][layer].add(pcb.ToMM(track.GetWidth()))
    for zone in board.Zones():
        if zone.GetNetname() and not zone.GetIsRuleArea():
            nets[zone.GetNetname()]["zone_layers"].update(
                copper_layer_names(board, zone.GetLayerSet()).split()
            )
    return nets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pcb_file", type=Path)
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args()
    pcb_file = args.pcb_file.resolve(strict=True)
    board = pcb.LoadBoard(str(pcb_file))
    source_hash = hashlib.sha256(pcb_file.read_bytes()).hexdigest()
    routes = inspect(board)
    rows = []
    for net_name, data in sorted(routes.items()):
        pads = " ".join(sorted(data["pads"]))
        lengths = " ".join(f"{key}={value:.4f}" for key, value in sorted(data["trace_lengths"].items()))
        widths = " ".join(
            f"{key}=" + ",".join(f"{width:.4f}" for width in sorted(values))
            for key, values in sorted(data["trace_widths"].items())
        )
        rows.append((
            net_name, pads, " ".join(sorted(data["layers"])), data["segments"],
            data["vias"], lengths, widths, " ".join(sorted(data["zone_layers"])), source_hash,
        ))
    args.csv_file.parent.mkdir(parents=True, exist_ok=True)
    with args.csv_file.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow((
            "net", "pads", "pad_copper_layers", "trace_segments", "through_vias",
            "trace_length_mm_by_layer", "trace_width_mm_by_layer", "zone_layers",
            "pcb_sha256",
        ))
        writer.writerows(rows)
    print(f"{pcb_file.name}: {len(rows)} nets, {sum(row[3] for row in rows)} segments, "
          f"{sum(row[4] for row in rows)} vias, {source_hash}")


if __name__ == "__main__":
    main()
