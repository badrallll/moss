#!/usr/bin/env python3
"""How busy is each side / corner of Sukhbaatar Square? Runs S0 and G2 with edge data.

Usage (inside the SUMO container, after the corridor study):
  STUDY_OUT=03-solution-simulation/output/corridor python3 scripts/square_side_load.py [minutes=30]
Writes results/square-side-load.csv
"""
import csv
import math
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter

sys.path.append(os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools"))
sys.path.insert(0, os.path.dirname(__file__))
import sumolib  # noqa: E402
from study_square_geometry import corner_nodes  # noqa: E402

OUT = os.environ.get("STUDY_OUT", "03-solution-simulation/output/corridor")
RES = os.environ.get("SIDE_RES", "03-solution-simulation/results/square-side-load.csv")
END = int(sys.argv[1]) * 60 if len(sys.argv) > 1 else 1800
SIDES = {"south (Peace Ave)": ("SW", "SE"), "east": ("SE", "NE"),
         "north": ("NE", "NW"), "west": ("NW", "SW")}
RUNS = {"S0 today": ("base.net.xml", "medium-S0.geo.rou.xml", []),
        "G2 clockwise loop": ("g2.net.xml", "medium-G2.geo.rou.xml",
                              ["medium-G2-geo.tls.add.xml", "medium-G2-geo.offsets.add.xml"])}


def on_segment(p, pa, pb, tol=30):
    vx, vy = pb[0] - pa[0], pb[1] - pa[1]
    L2 = vx * vx + vy * vy
    u = ((p[0] - pa[0]) * vx + (p[1] - pa[1]) * vy) / L2
    d = abs((p[0] - pa[0]) * vy - (p[1] - pa[1]) * vx) / math.sqrt(L2)
    return -0.05 <= u <= 1.05 and d <= tol


def groups(net, ref):
    c = {k: min(net.getNodes(), key=lambda m: math.dist(m.getCoord(), n.getCoord()))
         for k, n in ref.items()}  # same place in every net (node ids differ)
    g = {}
    for name, (a, b) in SIDES.items():
        pa, pb = c[a].getCoord(), c[b].getCoord()
        g["side " + name] = {e.getID() for e in net.getEdges()
                             if on_segment(e.getFromNode().getCoord(), pa, pb)
                             and on_segment(e.getToNode().getCoord(), pa, pb)}
    for k, n in c.items():  # every edge ending at the corner = its queue
        g["into corner " + k] = {e.getID() for e in n.getIncoming()}
    return g


def main():
    ref = corner_nodes(sumolib.net.readNet(f"{OUT}/boxed.net.xml"))
    print("corners:", {k: n.getID() for k, n in ref.items()})
    rows = []
    for tag, (netf, rou, adds) in RUNS.items():
        netp = f"{OUT}/{netf}"
        net = sumolib.net.readNet(netp)
        g = groups(net, ref)
        key = tag.split()[0]
        add = f"{OUT}/side-{key}.add.xml"
        dump = f"{OUT}/side-{key}.edges.xml"
        with open(add, "w") as f:
            f.write(f'<additional><edgeData id="d" file="{os.path.basename(dump)}" '
                    f'begin="0" end="{END}"/></additional>')
        cmd = ["sumo", "-n", netp, "-r", f"{OUT}/{rou}", "--end", str(END), "--seed", "42",
               "--time-to-teleport", "300", "--no-step-log", "--no-warnings",
               "-a", ",".join([f"{OUT}/{a}" for a in adds] + [add])]
        subprocess.run(cmd, check=True)
        data = {e.get("id"): e for e in ET.parse(dump).getroot().iter("edge")}
        # how many planned trips use each group at all (demand, before any jam)
        use = Counter()
        for v in ET.parse(f"{OUT}/{rou}").getroot().iter("vehicle"):
            r = v.find("route")
            if r is None:
                continue
            es = set(r.get("edges").split())
            for name, ids in g.items():
                if es & ids:
                    use[name] += 1
        for name, ids in g.items():
            ds = [data[i] for i in ids if i in data and data[i].get("sampledSeconds")]
            samp = sum(float(d.get("sampledSeconds")) for d in ds)
            length = sum(net.getEdge(i).getLength() for i in ids)
            wait = sum(float(d.get("waitingTime", 0)) for d in ds)
            entered = max([int(float(d.get("entered", 0))) for d in ds] or [0])
            spd = (sum(float(d.get("speed", 0)) * float(d.get("sampledSeconds")) for d in ds) / samp) if samp else 0
            rows.append({"scenario": tag, "group": name, "edges": len(ids), "length_m": round(length),
                         "trips_planned_through": use[name],
                         "max_entered_per_edge": entered,
                         "avg_cars_on_it": round(samp / END, 1),
                         "cars_per_100m": round(100 * samp / END / length, 1) if length else 0,
                         "stopped_share_pct": round(100 * wait / samp) if samp else 0,
                         "avg_speed_kmh": round(spd * 3.6, 1)})
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f"{'scenario':18} {'group':24} {'planned':>8} {'cars':>6} {'/100m':>6} {'stop%':>6} {'km/h':>6}")
    for r in rows:
        print(f"{r['scenario']:18} {r['group']:24} {r['trips_planned_through']:>8} {r['avg_cars_on_it']:>6} "
              f"{r['cars_per_100m']:>6} {r['stopped_share_pct']:>6} {r['avg_speed_kmh']:>6}")
    print("Saved", RES)


if __name__ == "__main__":
    main()
