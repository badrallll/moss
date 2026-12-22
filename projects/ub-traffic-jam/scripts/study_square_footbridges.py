#!/usr/bin/env python3
"""What-if: footbridges at Sukhbaatar Square, south (Peace Ave) and north (Sambuu St) (2026-12-22).

The crossings here are at the corner junctions, not mid-block: people walk with the parallel
green and turning cars must wait for them. The v2 model has no pedestrians, so this study adds
them, only around the square:
  - sidewalks on every road within 120 m of the four corner junctions, crossings guessed there
  - people walking across each crossing at the corners (both directions)
A footbridge = the crossings it replaces are removed from the network (netconvert discards them,
so the signal programs also lose their walk/clearance time) and their walkers leave the road.

Bridge sets (by the road a crossing goes over):
  south  Peace Ave crossings at J13 (SW corner) and J16 (SE corner) + the mid-block lights next to them
  north  Sambuu St crossings at the NW (Sükhbaatar St) and NE (University St) corners
Crossings over the side streets (Sükhbaatar, Chinggis, University, Olympic St) stay at grade.

Scenarios: Q0 no pedestrians (reference), Q1 today (all at grade), Q2 south bridges,
Q3 north bridges, Q4 both. Pedestrian volume is unknown, so two levels: PED_LEVELS people/h per
crossing. Cars, buses, signals elsewhere as W0 (study_whatif_v2.py); 90 s signal cycles.

Run inside the SUMO Docker image from the project folder:
  python3 scripts/study_square_footbridges.py
Output: 03-solution-simulation/results/square-footbridges.csv (+ output/square-footbridges/)
"""
import csv
import math
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import study_whatif_v2 as W  # noqa: E402
from build_corridor_v2 import TYPE_WEIGHTS  # noqa: E402

W.OUT = OUT = "03-solution-simulation/output/square-footbridges"
RES = os.environ.get("SQFB_RES", "03-solution-simulation/results/square-footbridges.csv")
sumolib = W.sumolib
PED_LEVELS = [int(x) for x in os.environ.get("SQFB_PEDS", "200,600").split(",")]
NEAR = 120          # m around each corner junction that gets sidewalks
SOUTH_EXTRA = ("1245746484", "8420678184", "14002450296")   # mid-block lights beside J13 / J16
TLS_OPTS = ["--tls.cycle.time", "90", "--tls.yellow.time", "3", "--tls.default-type", "static"]


def corners(net):
    return {k: W.tls_node(net, v) for k, v in W.SQUARE.items()}


def ped_net(base, name, discard=()):
    """base + sidewalks near the square + guessed crossings, minus `discard` crossings.
    Pass 1 guesses crossings; pass 2 discards (guessing again would re-add them) and rebuilds
    every signal program with the same options, so today and bridge nets are built alike."""
    net = sumolib.net.readNet(base)
    C = [n.getCoord() for n in corners(net).values()]
    near = lambda p: min(math.dist(p, c) for c in C) < NEAR
    eds = [e for e in net.getEdges() if e.allows("passenger")
           and near(e.getFromNode().getCoord()) and near(e.getToNode().getCoord())]
    sw = f"{OUT}/sidewalks.edg.xml"
    open(sw, "w").write("<edges>\n" + "\n".join(
        f'    <edge id="{e.getID()}" sidewalkWidth="3"/>' for e in eds) + "\n</edges>\n")
    guessed = f"{OUT}/guessed-{os.path.basename(base)}"   # one per base net
    if not os.path.exists(guessed):
        W.run(["netconvert", "-s", base, "-e", sw, "--crossings.guess", "--walkingareas",
               *TLS_OPTS, "-o", guessed])
    cmd = ["netconvert", "-s", guessed, "--tls.rebuild", *TLS_OPTS, "-o", f"{OUT}/{name}.net.xml"]
    if discard:
        con = f"{OUT}/{name}.discard.con.xml"
        open(con, "w").write("<connections>\n" + "\n".join(
            f'    <crossing node="{n}" edges="{e}" discard="true"/>' for n, e in discard)
            + "\n</connections>\n")
        cmd += ["--connection-files", con]
    W.run(cmd)
    return f"{OUT}/{name}.net.xml"


def crossings(netf):
    """[(crossing id, node id, crossed edges str, set of road names)] from the net file."""
    s = open(netf).read()
    names = {m.group(1): m.group(2) for m in re.finditer(r'<edge id="([^"]+)"[^>]*?name="([^"]*)"', s)}
    out = []
    for m in re.finditer(r'<edge id=":(.+)_c\d+" function="crossing" crossingEdges="([^"]+)"', s):
        cid = m.group(0).split('"')[1]
        out.append((cid, m.group(1), m.group(2), {names.get(e, "") for e in m.group(2).split()}))
    return out


def classify(netf):
    net = sumolib.net.readNet(netf)
    cn = corners(net)
    sets = {"south": [], "north": [], "side": []}
    for cid, node, edges, names in crossings(netf):
        at = next((k for k, n in cn.items() if n.getID() == node), None)
        extra = any(x in node for x in SOUTH_EXTRA)
        if at is None and not extra:
            continue                                   # crossings away from the square: no walkers
        peace = any("тайв" in n for n in names) or (extra and not any(names))
        if at in ("SW", "SE") and peace or extra:
            sets["south"].append((cid, node, edges))
        elif at in ("NW", "NE") and any("Самбуу" in n for n in names):
            sets["north"].append((cid, node, edges))
        else:
            sets["side"].append((cid, node, edges))
    return sets


def walk_ends(netf, same_set):
    """{crossing id: (edge a, pos a, edge b, pos b)}: the nearest sidewalks on either side of each
    crossing, walking through islands and the other half of a two-stage crossing (same_set)."""
    root = ET.parse(netf).getroot()
    adj, side_edges = {}, {}
    ped = lambda x: x.startswith(":") and re.search(r"_[wc]\d+$", x)
    for c in root.findall("connection"):
        f, t = c.get("from"), c.get("to")
        if ped(f) and ped(t):
            adj.setdefault(f, set()).add(t); adj.setdefault(t, set()).add(f)
        elif ped(t) and "_w" in t and not f.startswith(":"):
            side_edges.setdefault(t, set()).add(f)
        elif ped(f) and "_w" in f and not t.startswith(":"):
            side_edges.setdefault(f, set()).add(t)
    net = sumolib.net.readNet(netf)

    def reach(start, banned):
        seen, todo = {start} | banned, [start]
        while todo:
            x = todo.pop(0)
            if "_w" in x and side_edges.get(x):
                return x, sorted(side_edges[x])[0]
            for y in sorted(adj.get(x, ())):
                if y not in seen and ("_w" in y or y in same_set):
                    seen.add(y); todo.append(y)
        return None

    ends = {}
    for c in [x for x in adj if "_c" in x]:
        nb = sorted(adj[c])
        if len(nb) != 2:
            continue
        a, b = reach(nb[0], {c}), reach(nb[1], {c})
        if not a or not b or a[1] == b[1]:
            continue
        def pos(wa, eid):
            e = net.getEdge(eid)
            node = wa[1:].rsplit("_w", 1)[0]
            return round(max(0.5, e.getLength() - 1 if e.getToNode().getID() == node else 1.0), 1)
        ends[c] = (a[1], pos(*a), b[1], pos(*b))
    return ends


def ped_file(netf, tag, groups, per_hour):
    """groups: lists of crossings (south / north / side); walkers stay within their group."""
    ends = {}
    for g in groups:
        ends.update({c: v for c, v in walk_ends(netf, {x for x, _, _ in g}).items()
                     if c in {x for x, _, _ in g}})
    rows, used, pairs = [], 0, set()
    for cid, _, _ in [x for g in groups for x in g]:
        if cid not in ends:
            continue
        a, pa, b, pb = ends[cid]
        if frozenset((a, b)) in pairs:      # other half of a two-stage crossing: one flow per leg
            continue
        pairs.add(frozenset((a, b)))
        used += 1
        for d, (f, fp, t, tp) in enumerate(((a, pa, b, pb), (b, pb, a, pa))):
            rows.append(f'    <personFlow id="p{used}_{d}" begin="0" end="3600" '
                        f'period="{7200 / per_hour:.1f}" departPos="{fp}">\n'
                        f'        <walk from="{f}" to="{t}" arrivalPos="{tp}"/>\n    </personFlow>')
    f = f"{OUT}/{tag}.peds.rou.xml"
    open(f, "w").write("<routes>\n" + "\n".join(rows) + "\n</routes>\n")
    return f, used


def fix_stops(stops, netf):
    """Bus stops on lane _0 are on the sidewalk where one was added: move them to the kerb lane."""
    net = sumolib.net.readNet(netf)
    s = open(stops).read()
    def lane(m):
        e = net.getEdge(m.group(1))
        i = next(l.getIndex() for l in e.getLanes() if l.allows("bus") or l.allows("passenger"))
        return f'lane="{m.group(1)}_{i}"'
    open(stops, "w").write(re.sub(r'lane="([^"]+)_0"', lane, s))


def simulate(job):
    r = W.simulate(job)
    st = ET.parse(f"{OUT}/{job[0]}-s{job[4]}.stats.xml").getroot().find("pedestrianStatistics")
    r["peds_done"] = int(st.get("number")) if st is not None else 0
    r["ped_walk_s"] = round(float(st.get("duration")), 1) if st is not None and st.get("duration") else 0
    return r


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    vtypes = f"{OUT}/vtypes.add.xml"
    open(vtypes, "w").write(W.VTYPES)
    open(f"{OUT}/edge-types.txt", "w").write(TYPE_WEIGHTS)
    print("building nets ...", flush=True)
    base = W.build("base", False)
    today = ped_net(base, "today")
    sets = classify(today)
    for k, v in sets.items():
        print(f"  {k}: {len(v)} crossings {sorted({n[:30] for _, n, _ in v})}", flush=True)
    nets = {"today": today,
            "south": ped_net(base, "south", [(n, e) for _, n, e in sets["south"]]),
            "north": ped_net(base, "north", [(n, e) for _, n, e in sets["north"]]),
            "both": ped_net(base, "both", [(n, e) for _, n, e in sets["south"] + sets["north"]])}
    walk = {"today": [sets["south"], sets["north"], sets["side"]],
            "south": [sets["north"], sets["side"]], "north": [sets["south"], sets["side"]],
            "both": [sets["side"]]}
    scen = [("Q0 no pedestrians", "today", 0)]
    for p in PED_LEVELS:
        scen += [(f"Q1 today, {p} ped/h", "today", p), (f"Q2 south bridges, {p} ped/h", "south", p),
                 (f"Q3 north bridges, {p} ped/h", "north", p), (f"Q4 both, {p} ped/h", "both", p)]
    jobs, meta = [], []
    for scale in W.SCALES:
        trips, n = W.sample_trips(scale)
        for name, nk, p in scen:
            tag = f"d{int(scale * 100)}-{name.split()[0]}-{p}"
            netf = nets[nk]
            routes = f"{OUT}/{tag}.rou.xml"
            W.run(["duarouter", "-n", netf, "--route-files", trips, "-o", routes,
                   "--ignore-errors", "--no-warnings", "--seed", "42"])
            stops, bus = W.bus_file(netf, tag, False)
            fix_stops(stops, netf)
            rf = f"{routes},{bus}"
            used = 0
            if p:
                pf, used = ped_file(netf, tag, walk[nk], p)
                rf += f",{pf}"
            for seed in W.SEEDS:
                jobs.append((tag, netf, rf, [vtypes, stops], seed, n))
                meta.append({"demand_share": scale, "trips_per_hour": n, "scenario": name,
                             "ped_per_crossing": p, "walked_crossings": used, "seed": seed})
    print(f"running {len(jobs)} simulations ...", flush=True)
    with ProcessPoolExecutor(max_workers=int(os.environ.get("WHATIF_JOBS", "6"))) as ex:
        results = list(ex.map(simulate, jobs))
    rows = [{**m, **r} for m, r in zip(meta, results)]
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(f"\n{'demand':>6} {'scenario':<30} {'delay s':>8} {'done %':>7} {'gridlock':>8} {'peds':>6} {'walk s':>7}")
    for scale in W.SCALES:
        for name, _, _ in scen:
            rs = [r for r in rows if r["demand_share"] == scale and r["scenario"] == name]
            m = lambda k: sum(r[k] for r in rs) / len(rs)
            print(f"{int(scale * 100):>5}% {name:<30} {m('avg_delay_s'):>8.0f} "
                  f"{100 * m('trips_completed') / rs[0]['trips_demanded']:>6.0f}% "
                  f"{m('gridlock_teleports'):>8.0f} {m('peds_done'):>6.0f} {m('ped_walk_s'):>7.0f}")
    print("Saved", RES)


if __name__ == "__main__":
    main()
