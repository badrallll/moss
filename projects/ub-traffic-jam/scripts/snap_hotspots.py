#!/usr/bin/env python3
"""Snap hotspots.csv points to the nearest SUMO junction; fill sumo_junction and signalised.

Usage (SUMO Docker image): python3 snap_hotspots.py <net.xml> <hotspots.csv>
"""
import csv
import os
import sys

sys.path.append(os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools"))
import sumolib  # noqa: E402


def main(net_path: str, csv_path: str) -> None:
    net = sumolib.net.readNet(net_path)
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    for r in rows:
        r["sumo_junction"], r["signalised"] = "", ""
        if not r["lat"]:
            continue
        x, y = net.convertLonLat2XY(float(r["lon"]), float(r["lat"]))
        # prefer a signalised junction within 250 m, else the nearest junction where
        # 3+ major-road edges meet (a real intersection, not a shape point) within 250 m
        near = sorted(((n, ((n.getCoord()[0]-x)**2 + (n.getCoord()[1]-y)**2) ** .5)
                       for n in net.getNodes()), key=lambda t: t[1])[:400]
        major = ("trunk", "primary", "secondary", "tertiary")
        def is_major_junction(n):
            edges = [e for e in n.getIncoming() + n.getOutgoing() if any(m in e.getType() for m in major)]
            return len(edges) >= 3
        tl = [t for t in near if t[0].getType() == "traffic_light" and t[1] <= 250]
        mj = [t for t in near if is_major_junction(t[0]) and t[1] <= 250]
        pick = tl[0] if tl else (mj[0] if mj else None)
        if pick:
            r["sumo_junction"] = pick[0].getID()
            r["signalised"] = "yes" if pick[0].getType() == "traffic_light" else "no (in OSM)"
        print(f'{r["id"]} {r["name"]:<40} -> {r["sumo_junction"] or "-":<14} {r["signalised"] or "-":<12} '
              f'{pick[1]:.0f} m' if pick else f'{r["id"]} {r["name"]} -> no junction nearby')
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
