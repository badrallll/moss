#!/usr/bin/env python3
"""What-if K7: the J13/J16 package + square footbridges (K5) with a new signal plan at J13 (2026-12-22).

Why: with K5, J16 opens up and J13 becomes the bottleneck. netconvert's guessed J13 plan gives
each approach its own stage (split phasing): every approach gets 15 s green per 90 s, Peace Ave
EB and WB never run together, and the two mid-block lights joined into J13's program (bridged in
K5) still hold red ~77 s per cycle.

K7 plan for J13 (90 s, same offset as K5):
  1  Peace Ave through + right, both directions (rights yield to people on side-street crossings)
  2  Peace Ave protected lefts (+ rights)
  3  Chinggis Ave / Sükhbaatar St through + right
  4  Chinggis Ave / Sükhbaatar St protected lefts (+ rights)
  3 s yellow after each; the bridged mid-block links stay green.

Reuses K5's net, routes, buses, walkers, stops and offsets from study_sw_se_package.py.
Run inside the SUMO Docker image from the project folder, after that study:
  python3 scripts/study_j13_rephase.py
Appends K7 rows to 03-solution-simulation/results/sw-se-package.csv.
"""
import collections
import csv
import math
import os
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import study_sw_se_package as P  # noqa: E402

W, OUT = P.W, P.OUT
NET = f"{OUT}/boxed-bridges.net.xml"
GREEN = {"ew": 36, "ewl": 10, "ns": 22, "nsl": 8}
YELLOW = 3


def j13_program():
    net = P.sumolib.net.readNet(NET, withPrograms=True)
    x, y = net.convertLonLat2XY(W.SQUARE["SW"][1], W.SQUARE["SW"][0])
    tls = [t for t in net.getTrafficLights()
           if any(math.dist(c[0].getEdge().getToNode().getCoord(), (x, y)) < 45 for c in t.getConnections())]
    assert len(tls) == 1, [t.getID() for t in tls]
    t = tls[0]
    n = len(t.getPrograms()["0"].getPhases()[0].state)   # includes crossing links (no car connection)
    core = t.getConnections()
    # classify each link: approach edge, direction; core = edges ending at the J13 core node
    info = {}
    for i, o, k in core:
        e = i.getEdge()
        c = [c for c in i.getOutgoing() if c.getToLane() == o]
        info[k] = (e, c[0].getDirection().lower() if c else "s",
                   math.dist(e.getToNode().getCoord(), (x, y)) < 15)
    peace = lambda e: "тайв" in (e.getName() or "")   # noqa: E731
    cls = {}
    for k in range(n):
        if k not in info:
            cls[k] = "crossing"
            continue
        e, d, at_core = info[k]
        if not at_core:
            cls[k] = "always"                      # mid-block links (bridged lights)
        else:
            cls[k] = ("ew" if peace(e) else "ns") + ("l" if d in ("l", "t") else "r" if d == "r" else "s")
    print("  J13 links:", dict(collections.Counter(cls.values())), flush=True)

    def state(stage):
        s = []
        for k in range(n):
            c = cls[k]
            if c == "always":
                s.append("G")
            elif c == "crossing":
                s.append("G" if stage == "ew" else "r")       # side-street crossings walk with Peace through
            elif c[:2] == stage[:2] and (stage in ("ew", "ns") and c[2] in "sr" or stage in ("ewl", "nsl") and c[2] in "lr"):
                s.append("g" if c[2] == "r" and stage == "ew" else "G")
            else:
                s.append("r")
        return "".join(s)

    phases = []
    for st in ("ew", "ewl", "ns", "nsl"):
        g = state(st)
        nxt = state({"ew": "ewl", "ewl": "ns", "ns": "nsl", "nsl": "ew"}[st])
        y = "".join("y" if a in "Gg" and b == "r" else a for a, b in zip(g, nxt))
        phases.append(f'        <phase duration="{GREEN[st]}" state="{g}"/>')
        phases.append(f'        <phase duration="{YELLOW}" state="{y}"/>')
    tag_off = ET.parse(f"{OUT}/d60-K5.offsets.add.xml").getroot()
    off = next((el.get("offset") for el in tag_off if el.get("id") == t.getID()), "0")
    f = f"{OUT}/j13-rephase.tls.add.xml"
    open(f, "w").write(f'<additional>\n    <tlLogic id="{t.getID()}" type="static" programID="k7" offset="{off}">\n'
                       + "\n".join(phases) + "\n    </tlLogic>\n</additional>\n")
    print("  plan:", [(GREEN[s], state(s)) for s in GREEN], flush=True)
    return f


def main():
    tls = j13_program()
    corners = P.corner_edges(NET)
    rows = list(csv.DictReader(open(P.RES)))
    rows = [r for r in rows if not r["scenario"].startswith("K7")]
    jobs, meta = [], []
    for scale in W.SCALES:
        src = f"d{int(scale * 100)}-K5"
        n = int(next(r["trips_per_hour"] for r in rows if float(r["demand_share"]) == scale))
        routes = ",".join(f"{OUT}/{src}.{x}" for x in ("rou.xml", "bus.rou.xml", "peds.rou.xml"))
        adds = [f"{OUT}/vtypes.add.xml", f"{OUT}/{src}.stops.add.xml", tls]
        for seed in W.SEEDS:
            jobs.append((f"d{int(scale * 100)}-K7", NET, routes, adds, seed, n, corners))
            meta.append({"demand_share": scale, "trips_per_hour": n, "scenario": "K7 K5 + J13 replanned",
                         "ped_per_crossing": P.PEDS, "walked_crossings": "", "seed": seed})
    print(f"running {len(jobs)} simulations ...", flush=True)
    with ProcessPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(P.simulate, jobs))
    new = [{**m, **r} for m, r in zip(meta, res)]
    keys = list(rows[0].keys())
    with open(P.RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore"); w.writeheader(); w.writerows(rows + new)
    for scale in W.SCALES:
        for name in ("K0 today", "K5 K4 + all square bridges", "K7 K5 + J13 replanned"):
            rs = [r for r in rows + new if float(r["demand_share"]) == scale and r["scenario"] == name]
            m = lambda k: sum(float(r[k]) for r in rs) / len(rs)  # noqa: E731
            done = [round(100 * float(r["trips_completed"]) / float(r["trips_demanded"])) for r in rs]
            print(f"{int(scale * 100)}% {name:28} delay {m('avg_delay_s'):4.0f} done {sum(done) / 3:3.0f}% {done} "
                  f"gridlock {m('gridlock_teleports'):5.0f} J13 {m('J13_veh_per_h'):4.0f} "
                  f"{[int(float(r['J13_veh_per_h'])) for r in rs]} J16 {m('J16_veh_per_h'):4.0f}")


if __name__ == "__main__":
    main()
