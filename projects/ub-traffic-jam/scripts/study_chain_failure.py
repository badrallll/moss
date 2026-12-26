#!/usr/bin/env python3
"""Chain failure: Sukhbaatar Square blocks, then the Peace Ave buses lock up (2026-12-23).

Question (Badral): when the square is blocked, every bus on the main road is stuck and people wait
outside at -40 C. How far does the jam spread, how long are the bus gaps, what breaks the chain?

Incident: Peace Ave between J13 and J16 (south side, both directions) drops to 0.15 m/s for
20 min (t = 1500-2700 s). Not zero: a fully stopped vehicle is "teleported" by SUMO after 300 s,
which would let cars jump the block. 0.15 m/s passes roughly 1 vehicle per lane every 45 s.

  A0  today: bus lane on Peace Ave, boxes not kept clear, near-side stops. No incident
  A1  A0 + incident on all lanes
  A2  A0 + incident on the car lanes only (bus lane through the square stays free)
  A3  A1 with junction boxes kept clear + far-side stops
  A4  A3 + 80 % of cars heading for the block sent another way while it lasts
  A5  A4 + buses also detour round the block
  A6  boxes clear + far-side stops, no incident (reference for A3-A5)

Bus wait: people arrive evenly at every point of the bus route from the start of the incident to
the end of demand (t = 1500-3600 s) and take the next bus of any line. Real waits for ONE line are
longer. Buses run to the end of the simulation.

Run inside the SUMO Docker image from the project folder (needs output/corridor-v2):
  python3 scripts/study_chain_failure.py
Output: 03-solution-simulation/results/chain-failure.csv, chain-failure-timeline.csv
"""
import csv
import math
import os
import sys
import xml.etree.ElementTree as ET
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools"))
import study_sw_se_package as P  # noqa: E402
import study_buslane_v2 as B  # noqa: E402

W, S, sumolib = P.W, P.S, P.sumolib
OUT = P.OUT = S.OUT = W.OUT = "03-solution-simulation/output/chain-failure"
RES = os.environ.get("CHAIN_RES", "03-solution-simulation/results/chain-failure.csv")
SCALES = [float(x) for x in os.environ.get("CHAIN_SCALES", "0.4,0.6").split(",")]
SEEDS = [int(x) for x in os.environ.get("CHAIN_SEEDS", "1,2,3").split(",")]
T0, T1, DEMAND_END = 1500, 2700, 3600
CRAWL = 0.15
COLD_MIN = 10            # minutes outside, see chain-failure.md
DIVERT = 0.8
SCEN = {  # name: (net, far-side stops, blocked lanes, divert cars, divert buses)
    "A0 today, no incident": ("today", False, None, False, False),
    "A1 square blocked": ("today", False, "all", False, False),
    "A2 blocked, bus lane free": ("today", False, "cars", False, False),
    "A3 blocked, box clear + far stops": ("boxed", True, "all", False, False),
    "A4 A3 + cars diverted": ("boxed", True, "all", True, False),
    "A5 A4 + buses detour": ("boxed", True, "all", True, True),
    "A6 box clear + far stops, no incident": ("boxed", True, None, False, False),
}
ONLY = os.environ.get("CHAIN_ONLY")
if ONLY:
    SCEN = {k: v for k, v in SCEN.items() if k.split()[0] in ONLY.split(",")}


def block_edges(net):
    """Peace Ave edges lying between the SW and SE corners of the square."""
    a, b = (net.convertLonLat2XY(W.SQUARE[k][1], W.SQUARE[k][0]) for k in ("SW", "SE"))
    vx, vy = b[0] - a[0], b[1] - a[1]
    L2 = vx * vx + vy * vy
    out = []
    for e in net.getEdges():
        if not W.is_peace(e) or not e.allows("passenger"):
            continue
        x, y = sumolib.geomhelper.positionAtShapeOffset(e.getShape(), e.getLength() / 2)
        u = ((x - a[0]) * vx + (y - a[1]) * vy) / L2
        if 0.05 < u < 0.95 and abs((x - a[0]) * vy - (y - a[1]) * vx) / math.sqrt(L2) < 40:
            out.append(e.getID())
    return out


def bus_route(net, west):
    """Peace Ave end to end, on the main carriageway: the shortest path cuts through 0.3 m link
    edges at J13 that hang off the right-turn lane, so tiny edges are made expensive."""
    p = W.bus_line(net, west)
    adj = {}
    for e in net.getEdges():
        if e.allows("bus"):
            adj[e] = [f for f in e.getOutgoing() if f.allows("bus")]
    import heapq
    cost = lambda e: e.getLength() + (0 if W.is_peace(e) else 150)  # noqa: E731
    q, best, k = [(0, 0, p[0], (p[0],))], {}, 0
    while q:
        c, _, e, path = heapq.heappop(q)
        if e in best:
            continue
        best[e] = c
        if e == p[-1]:
            return list(path)
        for f in adj.get(e, []):
            if f not in best:
                k += 1
                heapq.heappush(q, (c + cost(f), k, f, path + (f,)))
    raise SystemExit("no bus route")


def missing_through(net):
    """Bus lanes that end at a junction on the bus route: (from lane, to lane) to add."""
    out = []
    for west in (True, False):
        r = bus_route(net, west)
        for e, f in zip(r, r[1:]):
            only = [ln for ln in e.getLanes() if ln.allows("bus") and not ln.allows("passenger")]
            if not only or any(c.getToLane().getEdge() == f for c in only[0].getOutgoing()):
                continue
            to = next(ln for ln in f.getLanes() if ln.allows("bus"))
            out.append((e.getID(), only[0].getIndex(), f.getID(), to.getIndex()))
    return out


def build_through(name, clear):
    """Bus-lane net in which buses can go straight on from the bus lane at every junction."""
    first = B.build_net(f"{name}-cut", clear, True)
    add = missing_through(sumolib.net.readNet(first))
    con = f"{OUT}/{name}-through.con.xml"
    txt = open(W.CON).read() if os.path.exists(W.CON) else "<connections>\n</connections>\n"
    rows = "".join(f'    <connection from="{a}" to="{b}" fromLane="{i}" toLane="{j}"/>\n' for a, i, b, j in add)
    open(con, "w").write(txt.replace("</connections>", rows + "</connections>"))
    saved, W.CON = W.CON, con
    try:
        out = B.build_net(name, clear, True)
    finally:
        W.CON = saved
    left = missing_through(sumolib.net.readNet(out))
    print(f"  {name}: bus lane was cut at {len(add)} places {add}; still cut: {left}", flush=True)
    return out


def bus_files(netf, tag, far):
    """Buses to the end of the run. Near-side stops go on the last edge of 60 m or more before the
    stop line (study_whatif_v2 put them on an 11 m edge: a 10 m stop for a 12 m bus)."""
    net = sumolib.net.readNet(netf)
    routes, flows, stops = [], [], []
    for name, west, jid in (("WB", True, "J13"), ("EB", False, "J01")):
        path = bus_route(net, west)
        xy = net.convertLonLat2XY(W.J[jid][1], W.J[jid][0])
        i = min(range(len(path)), key=lambda k: math.dist(path[k].getToNode().getCoord(), xy))
        if far:
            e, a, b = W.stop_on(path, path[i].getToNode(), True)
        else:
            e = next(x for x in reversed(path[:i + 1]) if x.getLength() >= 60)
            b = e.getLength() - 1
            a = max(0.0, b - 60)
        ln = next(x for x in e.getLanes() if x.allows("bus"))
        stops.append(f'    <busStop id="stop_{jid}" lane="{ln.getID()}" startPos="{a:.1f}" endPos="{b:.1f}"/>')
        routes.append(f'    <route id="r{name}" edges="{" ".join(x.getID() for x in path)}"/>')
        flows.append(f'    <flow id="bus{name}" type="bus" begin="0" end="{W.END}" period="{3600 / W.BUS_PER_HOUR:.1f}" '
                     f'route="r{name}" departLane="first">\n        <stop busStop="stop_{jid}" duration="{W.DWELL}"/>\n    </flow>')
    add, rou = f"{OUT}/{tag}.stops.add.xml", f"{OUT}/{tag}.bus.rou.xml"
    open(add, "w").write("<additional>\n" + "\n".join(stops) + "\n</additional>\n")
    open(rou, "w").write("<routes>\n" + "\n".join(routes + flows) + "\n</routes>\n")
    return add, rou


def bus_paths(busf):
    return {r.get("id")[1:]: r.get("edges").split() for r in ET.parse(busf).getroot().iter("route")}


def simulate(job):
    import libsumo as traci
    tag, netf, routes, adds, seed, n, blocked, how, cars, buses, paths = job
    base = f"{OUT}/{tag}-s{seed}"
    stats, ed, add = f"{base}.stats.xml", f"{base}.ed.xml", f"{base}.ed.add.xml"
    open(add, "w").write(f'<additional><edgeData id="ed" file="{os.path.basename(ed)}" period="60" '
                         'excludeEmpty="true"/></additional>')
    traci.start(["sumo", "-n", netf, "-r", routes, "-a", ",".join(adds + [add]), "--end", str(W.END),
                 "--step-length", W.STEP, "--seed", str(seed), "--time-to-teleport", "300",
                 "--no-step-log", "--no-warnings", "--collision.action", "warn",
                 "--statistic-output", stats, "--duration-log.statistics"])
    lanes = {}
    for e in blocked:
        for i in range(traci.edge.getLaneNumber(e)):
            ln = f"{e}_{i}"
            al = traci.lane.getAllowed(ln)
            if al and "passenger" not in al and not (how == "all" and "bus" in al):
                continue                     # sidewalks, and the bus lane in A2
            lanes[ln] = traci.lane.getMaxSpeed(ln)
    pos = {k: {e: i for i, e in enumerate(p)} for k, p in paths.items()}
    seen, passed, stuck, diverted, bset, handled = {}, {k: [] for k in paths}, [], 0, set(blocked), set()
    detoured = set()
    k = 0
    while traci.simulation.getTime() < W.END:
        traci.simulationStep()
        k += 1
        if k % 2:
            continue
        now = int(traci.simulation.getTime())
        if how and now == T0:
            for ln in lanes:
                traci.lane.setMaxSpeed(ln, CRAWL)
        if how and now == T1:
            for ln, v in lanes.items():
                traci.lane.setMaxSpeed(ln, v)
        ids = traci.vehicle.getIDList()
        nbus = nstop = 0
        for v in ids:
            if not v.startswith("bus"):
                continue
            nbus += 1
            line = v[3:5]
            i = pos[line].get(traci.vehicle.getRoadID(v))
            if i is not None and i > seen.get(v, -1):
                # a detour or a teleport skips points: riders there were not served
                passed[line].append((v, i, now, seen.get(v, -1)))
                seen[v] = i
            if traci.vehicle.getSpeed(v) < 1.4 and not traci.vehicle.isAtBusStop(v):
                nstop += 1
        if now % 60 == 0:
            stuck.append((now, nbus, nstop, len(ids)))
        if how and T0 <= now < T1 and now % 10 == 0 and (cars or buses):
            for v in ids:
                isbus = v.startswith("bus")
                if v in handled or (isbus and not buses) or (not isbus and not cars):
                    continue
                r, at = traci.vehicle.getRoute(v), traci.vehicle.getRouteIndex(v)
                if traci.vehicle.getRoadID(v) in bset or not bset.intersection(r[max(at, 0) + 1:]):
                    continue
                handled.add(v)
                if isbus:
                    detoured.add(v)
                if not isbus and (hash_int(v) % 100) >= DIVERT * 100:
                    continue
                try:
                    traci.vehicle.rerouteTraveltime(v, True)
                except traci.TraCIException:
                    continue
                diverted += not bset.intersection(traci.vehicle.getRoute(v)[max(at, 0) + 1:])
    places = {k: [i for i, e in enumerate(p) if i > 1 and traci.lane.getLength(f'{e}_0') >= 100]
              for k, p in paths.items()}
    traci.close()
    r = ET.parse(stats).getroot()
    v, t = r.find("vehicles"), r.find("vehicleTripStatistics")
    out = {"trips_demanded": n, "trips_completed": int(t.get("count")),
           "avg_delay_s": round(float(t.get("timeLoss"))),
           "gridlock_teleports": int(r.find("teleports").get("total")),
           "collisions": int(r.find("safety").get("collisions")), "diverted": diverted}
    out.update(bus_waits(passed, paths, places, detoured))
    out["max_buses_stopped"] = max(x[2] for x in stuck if T0 <= x[0] <= DEMAND_END)
    jam = jam_km(ed, netf)
    out["jam_km_before"] = round(jam.get(T0 - 60, (0, 0))[0], 2)
    out["jam_km_peak"] = round(max(x[0] for m, x in jam.items() if T0 <= m <= DEMAND_END), 2)
    line = [(tag, seed, m, nb, ns, nv, *map(lambda z: round(z, 2), jam.get(m - 60, (0, 0))))
            for m, nb, ns, nv in stuck]
    return out, line


def hash_int(s):
    import zlib
    return zlib.crc32(s.encode())


def bus_waits(passed, paths, places, detoured):
    """Wait of someone arriving at each route point every 15 s of [T0, DEMAND_END]."""
    waits = []
    for line, p in paths.items():
        times = {i: [] for i in range(len(p))}
        for v, i, now, last in passed[line]:
            for j in ([i] if v in detoured else range(last + 1, i + 1)):
                times[j].append(now)
        for i in places[line]:
            ts = sorted(times[i])
            for a in range(T0, DEMAND_END, 15):
                waits.append(next((x for x in ts if x >= a), W.END) - a)
    waits.sort()
    n = len(waits)
    return {"wait_mean_min": round(sum(waits) / n / 60, 1), "wait_p90_min": round(waits[int(.9 * n)] / 60, 1),
            "wait_max_min": round(waits[-1] / 60, 1),
            "wait_over_cold_pct": round(100 * sum(w > COLD_MIN * 60 for w in waits) / n)}


def jam_km(ed, netf):
    """minute start -> (km of road moving under 5 km/h, of which on Peace Ave)."""
    net = sumolib.net.readNet(netf)
    L = {e.getID(): (e.getLength() / 1000, W.is_peace(e)) for e in net.getEdges() if e.allows("passenger")}
    out = {}
    for iv in ET.parse(ed).getroot().iter("interval"):
        a = b = 0.0
        for e in iv.iter("edge"):
            x = L.get(e.get("id"))
            if x and e.get("speed") and float(e.get("speed")) * 3.6 < 5 and float(e.get("density", 0)) > 20:
                a += x[0]; b += x[0] * x[1]
        out[int(float(iv.get("begin")))] = (a, b)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    open(f"{OUT}/edge-types.txt", "w").write(S.TYPE_WEIGHTS)
    B.OSM_BUS = f"{OUT}/ub-buslane.osm"
    print(f"tagged {B.tag_bus_lanes()} ways", flush=True)
    nets = {}
    for name, clear in (("today", False), ("boxed", True)):
        at = S.ped_net(build_through(name, clear), f"{name}-at-grade")
        nets[name] = (at, S.classify(at), block_edges(sumolib.net.readNet(at)))
        print(f"  {name}: blocked edges {nets[name][2]}", flush=True)
    vt = f"{OUT}/vtypes-bus.add.xml"
    open(vt, "w").write(B.VTYPES_BUS)
    jobs, meta = [], []
    for scale in SCALES:
        trips, n = W.sample_trips(scale)
        for name, (nk, far, how, cars, buses) in SCEN.items():
            netf, sets, blocked = nets[nk]
            tag = f"d{int(scale * 100)}-{name.split()[0]}"
            routes = f"{OUT}/{tag}.rou.xml"
            W.run(["duarouter", "-n", netf, "--route-files", trips, "-o", routes,
                   "--ignore-errors", "--no-warnings", "--seed", "42"])
            stops, busf = bus_files(netf, tag, far)
            paths = bus_paths(busf)
            if name == next(iter(SCEN)):
                print("  blocked edges on bus routes:",
                      {k: sum(e in blocked for e in p) for k, p in paths.items()}, flush=True)
            pf, _ = S.ped_file(netf, tag, [sets["south"], sets["north"], sets["side"]], P.PEDS)
            for seed in SEEDS:
                jobs.append((tag, netf, f"{routes},{busf},{pf}", [vt, stops], seed, n, blocked, how, cars, buses, paths))
                meta.append({"demand_share": scale, "scenario": name, "seed": seed})
    print(f"running {len(jobs)} simulations ...", flush=True)
    with Pool(int(os.environ.get("CHAIN_JOBS", "4")), maxtasksperchild=1) as ex:
        res = ex.map(simulate, jobs, chunksize=1)
    rows = [{**m, **r} for m, (r, _) in zip(meta, res)]
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    with open(RES.replace(".csv", "-timeline.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["run", "seed", "t_s", "buses", "buses_stopped", "vehicles", "jam_km", "jam_km_peace"])
        for _, line in res:
            w.writerows(line)
    keys = ["trips_completed", "avg_delay_s", "gridlock_teleports", "wait_mean_min", "wait_p90_min", "wait_max_min",
            "wait_over_cold_pct", "max_buses_stopped", "jam_km_before", "jam_km_peak", "diverted", "collisions"]
    print("\n" + f"{'scenario':<42}" + "".join(f"{k[:11]:>12}" for k in keys))
    for scale in SCALES:
        for name in SCEN:
            rs = [r for r in rows if r["demand_share"] == scale and r["scenario"] == name]
            print(f"{int(scale * 100)}% {name:<38}" + "".join(f"{sum(r[k] for r in rs) / len(rs):>12.1f}" for k in keys))
            print(" " * 6 + "seeds wait>10min %:", [r["wait_over_cold_pct"] for r in rs], "mean:", [r["wait_mean_min"] for r in rs])
    print("Saved", RES)


if __name__ == "__main__":
    main()
