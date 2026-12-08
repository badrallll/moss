#!/usr/bin/env python3
"""Map the candidate hotspots on the central UB network.

Usage (SUMO Docker image): python3 plot_hotspots.py <net.xml> <hotspots.csv> <out.png> [ID,ID,... [pad_m]]
With IDs, the map frames only those hotspots (close-up).
"""
import csv
import os
import sys

sys.path.append(os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools"))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
import sumolib  # noqa: E402

STYLE = {"trunk": (2.4, "#1f2937"), "primary": (1.8, "#374151"), "secondary": (1.2, "#4b5563"),
         "tertiary": (0.8, "#6b7280")}


def main(net_path, csv_path, out_path, ids=None, pad="1200"):
    net = sumolib.net.readNet(net_path)
    rows = [r for r in csv.DictReader(open(csv_path, encoding="utf-8")) if r["lat"]]
    pts = {r["id"]: net.convertLonLat2XY(float(r["lon"]), float(r["lat"])) for r in rows}
    frame = [pts[i] for i in ids.split(",")] if ids else list(pts.values())
    xs, ys = [p[0] for p in frame], [p[1] for p in frame]
    pad = float(pad)
    box = (min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad)

    groups = {}
    for e in net.getEdges():
        cls = e.getType().replace("highway.", "").replace("_link", "")
        st = STYLE.get(cls, (0.3, "#d1d5db"))
        groups.setdefault(st, []).append(e.getShape())
    title = "UB candidate traffic hotspots (from JICA, World Bank, UNESCAP, city plans, contributors)"
    tls = [n.getCoord() for n in net.getNodes() if n.getType() == "traffic_light"]

    fig, ax = plt.subplots(figsize=(16, 10), dpi=150)
    for (w, c), segs in sorted(groups.items()):
        ax.add_collection(LineCollection(segs, linewidths=w, colors=c, zorder=1 if w < 0.5 else 2))
    ax.scatter(*zip(*tls), s=10, c="#9ca3af", zorder=3, label="Traffic light in OSM")
    colour = {"junction": "#dc2626", "railway crossing": "#7c3aed", "road section": "#ea580c"}
    for r in rows:
        x, y = pts[r["id"]]
        ax.scatter([x], [y], s=160, c=colour[r["type"]], edgecolors="white", linewidths=1.5, zorder=5)
        ax.annotate(f'{r["id"]} {r["name_mn"]}', (x, y), xytext=(7, 7), textcoords="offset points",
                    fontsize=9, zorder=4, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=.6))
    for t, c in colour.items():
        ax.scatter([], [], s=100, c=c, label=f"Hotspot: {t}")
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3])
    ax.set_aspect("equal"); ax.axis("off")
    ax.legend(loc="lower right", frameon=True, fontsize=10)
    ax.set_title(title if not ids else "Close-up: " + ", ".join(ids.split(",")), fontsize=14)
    fig.savefig(out_path, bbox_inches="tight", facecolor="white")
    print("Saved", out_path)


if __name__ == "__main__":
    main(*sys.argv[1:6])
