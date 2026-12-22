#!/usr/bin/env python3
"""What-if: why J13 (SW corner) and J16 (SE corner) of Sukhbaatar Square stay jammed, and a
package of fixes for them (2026-12-22). Model v2 with pedestrians round the square, as in
study_square_footbridges.py, at 600 people/h per crossing.

Diagnosis (square-footbridges, all bridges, 60 % cars): J13 passed only ~370 veh/h, i.e. gridlock,
not signal capacity. Worst queues: westbound Peace Ave into J16 and from J16 into J13 (265 m link,
66 % occupied); westbound bus stop at J13's stop line; 5 stages at J13 (17 s lost per 90 s);
J13 and J16 signals not coordinated.

Scenarios (people cross at grade unless stated):
  K0 today
  K1 box kept clear (netconvert keep-clear on all junctions, as W1)
  K2 far-side bus stops: WB stop moved past J13 (EB stop past J01 too, as W2)
  K3 J13 + J16 coordinated: green-wave offsets from tlsCoordinator, kept for these two only
  K4 K1 + K2 + K3
  K5 K4 + all square footbridges (south + north)
  K6 K5 + clockwise one-way loop round the square (G2/W5)

Extra metric: vehicles through J13 and J16 per hour (left their incoming edges), and their
waiting time, from edgeData over the demand hour.

Run inside the SUMO Docker image from the project folder:
  python3 scripts/study_sw_se_package.py
Output: 03-solution-simulation/results/sw-se-package.csv (+ output/sw-se-package/, not in git)
"""
import csv
import os
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import study_square_footbridges as S  # noqa: E402

W = S.W
sumolib = S.sumolib
OUT = S.OUT = W.OUT = "03-solution-simulation/output/sw-se-package"
RES = os.environ.get("SWSE_RES", "03-solution-simulation/results/sw-se-package.csv")
PEDS = int(os.environ.get("SWSE_PEDS", "600"))
CORNERS = ("SW", "SE")      # J13, J16 in W.SQUARE


def nets():
    base = W.build("base", False)
    boxed = W.build("boxed", True)
    cw = W.loop_edges(sumolib.net.readNet(boxed))
    loop = W.build("loop", True, ["--remove-edges.explicit", ",".join(cw)], removed=cw)
    out = {}
    for name, b in (("today", base), ("boxed", boxed), ("loop", loop)):
        t = S.ped_net(b, f"{name}-at-grade")
        sets = S.classify(t)
        out[name] = (t, sets)
        if name != "today":
            out[name + "-bridges"] = (S.ped_net(b, f"{name}-bridges",
                                                [(n, e) for _, n, e in sets["south"] + sets["north"]]),
                                      {"south": [], "north": [], "side": sets["side"]})
        print(f"  {name}: crossings south {len(sets['south'])} north {len(sets['north'])} "
              f"side {len(sets['side'])}", flush=True)
    return out


def corner_tls(netf):
    net = sumolib.net.readNet(netf)
    ids = set()
    for k in CORNERS:
        node = W.tls_node(net, W.SQUARE[k])
        for t in net.getTrafficLights():
            if any(c[0].getEdge().getToNode().getID() == node.getID() for c in t.getConnections()):
                ids.add(t.getID())
    return ids


def coordinate(netf, routes, tag):
    """Offsets from tlsCoordinator, kept only for the J13 and J16 programs."""
    off = f"{OUT}/{tag}.offsets-all.add.xml"
    W.run(["python3", f"{W.TOOLS}/tlsCoordinator.py", "-n", netf, "-r", routes, "-o", off])
    keep = corner_tls(netf)
    root = ET.parse(off).getroot()
    for el in list(root):
        if el.get("id") not in keep:
            root.remove(el)
    out = f"{OUT}/{tag}.offsets.add.xml"
    ET.ElementTree(root).write(out)
    return out, [(el.get("id"), el.get("offset")) for el in root]


def corner_edges(netf, r=45):
    """Approaches ending within r m of each corner point (a junction may be split into several
    nodes, e.g. J13 in the loop net), counted the same way in every net."""
    import math
    net = sumolib.net.readNet(netf)
    out = {}
    for k in CORNERS:
        x, y = net.convertLonLat2XY(W.SQUARE[k][1], W.SQUARE[k][0])
        out[k] = [e.getID() for e in net.getEdges()
                  if math.dist(e.getToNode().getCoord(), (x, y)) < r <= math.dist(e.getFromNode().getCoord(), (x, y))]
    return out


def simulate(job):
    tag, netf, routes, adds, seed, n, corners = job
    ed = f"{OUT}/{tag}-s{seed}.ed.xml"
    add = f"{OUT}/{tag}-s{seed}.ed.add.xml"
    open(add, "w").write(f'<additional><edgeData id="ed" file="{os.path.basename(ed)}" begin="0" end="3600"/></additional>')
    r = W.simulate((tag, netf, routes, adds + [add], seed, n))
    st = ET.parse(f"{OUT}/{tag}-s{seed}.stats.xml").getroot().find("pedestrianStatistics")
    r["peds_done"] = int(st.get("number")) if st is not None else 0
    edges = {e.get("id"): e for e in ET.parse(ed).getroot().iter("edge")}
    for k, ids in corners.items():
        name = {"SW": "J13", "SE": "J16"}[k]
        r[f"{name}_veh_per_h"] = int(sum(float(edges[i].get("left", 0)) for i in ids if i in edges))
        r[f"{name}_wait_veh_min"] = int(sum(float(edges[i].get("waitingTime", 0)) for i in ids if i in edges) / 60)
    return r


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    vtypes = f"{OUT}/vtypes.add.xml"
    open(vtypes, "w").write(W.VTYPES)
    open(f"{OUT}/edge-types.txt", "w").write(S.TYPE_WEIGHTS)
    print("building nets ...", flush=True)
    N = nets()
    scen = {  # name: (net key, far-side stops, coordinate J13/J16)
        "K0 today": ("today", False, False),
        "K1 box kept clear": ("boxed", False, False),
        "K2 far-side bus stops": ("today", True, False),
        "K3 J13+J16 coordinated": ("today", False, True),
        "K4 package K1+K2+K3": ("boxed", True, True),
        "K5 K4 + all square bridges": ("boxed-bridges", True, True),
        "K6 K5 + clockwise loop": ("loop-bridges", True, True),
    }
    jobs, meta = [], []
    for scale in W.SCALES:
        trips, n = W.sample_trips(scale)
        for name, (nk, far, coord) in scen.items():
            netf, sets = N[nk]
            tag = f"d{int(scale * 100)}-{name.split()[0]}"
            routes = f"{OUT}/{tag}.rou.xml"
            W.run(["duarouter", "-n", netf, "--route-files", trips, "-o", routes,
                   "--ignore-errors", "--no-warnings", "--seed", "42"])
            stops, bus = W.bus_file(netf, tag, far)
            S.fix_stops(stops, netf)
            pf, used = S.ped_file(netf, tag, [sets["south"], sets["north"], sets["side"]], PEDS)
            adds = [vtypes, stops]
            if coord:
                off, kept = coordinate(netf, routes, tag)
                adds.append(off)
                if scale == W.SCALES[0]:
                    print(f"  {name}: offsets {kept}", flush=True)
            corners = corner_edges(netf)
            for seed in W.SEEDS:
                jobs.append((tag, netf, f"{routes},{bus},{pf}", adds, seed, n, corners))
                meta.append({"demand_share": scale, "trips_per_hour": n, "scenario": name,
                             "ped_per_crossing": PEDS, "walked_crossings": used, "seed": seed})
    print(f"running {len(jobs)} simulations ...", flush=True)
    with ProcessPoolExecutor(max_workers=int(os.environ.get("WHATIF_JOBS", "6"))) as ex:
        results = list(ex.map(simulate, jobs))
    rows = [{**m, **r} for m, r in zip(meta, results)]
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(f"\n{'demand':>6} {'scenario':<28} {'delay':>6} {'done':>5} {'gridlk':>6} {'J13/h':>6} {'J16/h':>6}")
    for scale in W.SCALES:
        for name in scen:
            rs = [r for r in rows if r["demand_share"] == scale and r["scenario"] == name]
            m = lambda k: sum(r[k] for r in rs) / len(rs)
            print(f"{int(scale * 100):>5}% {name:<28} {m('avg_delay_s'):>6.0f} "
                  f"{100 * m('trips_completed') / rs[0]['trips_demanded']:>4.0f}% "
                  f"{m('gridlock_teleports'):>6.0f} {m('J13_veh_per_h'):>6.0f} {m('J16_veh_per_h'):>6.0f}")
    print("Saved", RES)


if __name__ == "__main__":
    main()
