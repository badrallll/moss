#!/usr/bin/env python3
"""Draw the UB SUMO network: roads by class, signalised junctions in red.

Usage: python3 plot_net.py <net.xml> <out.png>
Needs matplotlib (available in the SUMO Docker image).
"""
import sys
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

STYLE = {  # road class -> (width, colour, draw order)
    "motorway": (2.2, "#1f2937", 5), "trunk": (2.2, "#1f2937", 5),
    "primary": (1.6, "#374151", 4), "secondary": (1.1, "#4b5563", 3),
    "tertiary": (0.8, "#6b7280", 2),
}
DEFAULT = (0.25, "#c7cbd1", 1)


def main(net_path: str, out_path: str) -> None:
    root = ET.parse(net_path).getroot()
    groups = {}
    for e in root.iter("edge"):
        if e.get("function") == "internal":
            continue
        cls = e.get("type", "").replace("highway.", "").replace("_link", "")
        lane = e.find("lane")
        pts = [tuple(map(float, p.split(","))) for p in lane.get("shape").split()]
        groups.setdefault(STYLE.get(cls, DEFAULT), []).append(pts)
    tls = [(float(j.get("x")), float(j.get("y"))) for j in root.iter("junction")
           if j.get("type") == "traffic_light"]

    fig, ax = plt.subplots(figsize=(16, 9), dpi=150)
    for (w, c, z), segs in sorted(groups.items(), key=lambda kv: kv[0][2]):
        ax.add_collection(LineCollection(segs, linewidths=w, colors=c, zorder=z))
    ax.scatter(*zip(*tls), s=14, c="#dc2626", zorder=10, label=f"Signalised junction ({len(tls)})")
    ax.autoscale(); ax.set_aspect("equal"); ax.axis("off")
    ax.legend(loc="lower left", frameon=False, fontsize=11)
    ax.set_title("Ulaanbaatar road network (SUMO, from OpenStreetMap 2026-12-08)", fontsize=14)
    fig.savefig(out_path, bbox_inches="tight", facecolor="white")
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
