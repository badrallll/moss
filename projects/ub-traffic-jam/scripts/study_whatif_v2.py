#!/usr/bin/env python3
"""What-if scenarios on the Peace Ave corridor model v2 (2026-12-20).

Ideas come from the satellite check of J05/J13/J16/J01 (02-research/hotspots/):
buses dwelling at the stop line (J13 westbound, J01 eastbound), blocked junction boxes,
J13 and J16 spilling back into each other.

Differences from the v1 corridor study (peace-ave-corridor.md):
  - model v2 (signals J05-J13, west box edge, J16 lanes)
  - step length 0.5 s and driver type m2 (minGap 2.0 m, tau 0.9 s): v1 runs at 1 s step with
    tau < step made cars collide and teleport (found 2026-12-18)
  - bus lines on Peace Ave in both directions, stopping in the kerb lane (blocks it while dwelling)
  - demand scaled to 40 % and 60 % of 10,286 trips/h: at 100 % v2 gridlocks in every set-up,
    and demand is not refitted yet, so read results as a comparison, not a forecast

Scenarios:
  W0 today        fixed 90 s signals, box not kept clear, bus stops just before J13 (WB) and J01 (EB)
  W1 box          + junction boxes kept clear (yellow box enforced)
  W2 far-side     bus stops moved just past J13 and J01 (box not enforced)
  W3 box+far      W1 + W2
  W4 +timing      W3 + Webster cycle/splits, 2 s all-red, green-wave offsets
  W5 +loop        W4 + clockwise one-way loop round Sukhbaatar Square (G2)

Run inside the SUMO Docker image from the project folder:
  python3 scripts/study_whatif_v2.py
Output: 03-solution-simulation/results/whatif-v2.csv (+ output/whatif-v2/, not in git)
"""
import csv
import math
import os
import random
import subprocess
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
from build_corridor_v2 import BOX, CON, OSM, SIGNAL_JUNCTIONS, TYPE_WEIGHTS  # noqa: E402
from build_corridor_v2 import COMMON as V2_COMMON  # noqa: E402

TOOLS = os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools")
sys.path.append(TOOLS)
import sumolib  # noqa: E402

OUT = "03-solution-simulation/output/whatif-v2"
RES = os.environ.get("WHATIF_RES", "03-solution-simulation/results/whatif-v2.csv")
TRIPS = "03-solution-simulation/output/corridor-v2/medium.trips.xml"   # 10,286 trips/h
SCALES = [float(s) for s in os.environ.get("WHATIF_SCALES", "0.4,0.6").split(",")]
SEEDS = [int(s) for s in os.environ.get("WHATIF_SEEDS", "1,2,3").split(",")]
END = 5400                 # 1 h demand + 30 min to clear
STEP = "0.5"
BUS_PER_HOUR = 60          # per direction on Peace Ave
DWELL = 30                 # s at each stop
J = {"J13": (47.916767, 106.916251), "J01": (47.918971, 106.943235)}
SQUARE = {"SW": (47.91677, 106.91625), "SE": (47.91716, 106.91980),
          "NE": (47.92222, 106.91844), "NW": (47.92208, 106.91555)}
SIDES = [("NW", "NE"), ("NE", "SE"), ("SW", "NW")]
VTYPES = f"""<additional>
    <vType id="DEFAULT_VEHTYPE" minGap="2.0" tau="0.9"/>
    <vType id="bus" vClass="passenger" guiShape="bus" length="12" minGap="2.0" tau="0.9"
           accel="1.2" decel="4.0" maxSpeed="16.7" color="0,140,255"/>
</additional>
"""


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"FAILED: {' '.join(cmd)}\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    return r.stdout + r.stderr


def build(name, keep_clear, extra=(), removed=()):
    """Same two passes as build_corridor_v2.py, with keep-clear and extra options.
    `removed`: edges taken out, so J16 lane fixes that mention them are dropped."""
    netf = f"{OUT}/{name}.net.xml"
    common = list(V2_COMMON)
    i = common.index("--default.junctions.keep-clear")
    common[i + 1] = "true" if keep_clear else "false"
    run(["netconvert", *common, *extra, "-o", netf])
    con = CON
    if removed and os.path.exists(CON):   # drop J16 lane fixes on edges no longer in the net
        import re
        have = {e.getID() for e in sumolib.net.readNet(netf).getEdges()}
        con = f"{OUT}/{name}.con.xml"
        keep = [ln for ln in open(CON)
                if all(x in have for x in re.findall(r'(?:from|to)="([^"]+)"', ln))]
        open(con, "w").write("".join(keep))
    ids = ",".join(sum(SIGNAL_JUNCTIONS.values(), []))
    run(["netconvert", "-s", netf, "--tls.set", ids, "--tls.join", "--tls.join-dist", "60",
         "--tls.cycle.time", "90", "--tls.yellow.time", "3", "-o", netf]
        + (["--connection-files", con] if os.path.exists(con) else []))
    return netf


def tls_node(net, latlon):
    x, y = net.convertLonLat2XY(latlon[1], latlon[0])
    return min((n for n in net.getNodes() if n.getType() == "traffic_light"),
               key=lambda n: math.dist(n.getCoord(), (x, y)))


def loop_edges(net):
    """Edges on the W, N, E sides of the square that run against the clockwise loop."""
    c = {k: tls_node(net, v).getCoord() for k, v in SQUARE.items()}
    remove = []
    for a, b in SIDES:
        pa, pb = c[a], c[b]
        vx, vy = pb[0] - pa[0], pb[1] - pa[1]
        L2 = vx * vx + vy * vy
        for e in net.getEdges():
            f, t = e.getFromNode().getCoord(), e.getToNode().getCoord()
            ok = True
            for p in (f, t):
                u = ((p[0] - pa[0]) * vx + (p[1] - pa[1]) * vy) / L2
                d = abs((p[0] - pa[0]) * vy - (p[1] - pa[1]) * vx) / math.sqrt(L2)
                ok &= -0.05 <= u <= 1.05 and d <= 30
            if ok and ((t[0] - f[0]) * vx + (t[1] - f[1]) * vy) < 0:
                remove.append(e.getID())
    return remove


def is_peace(e):
    return "тайв" in (e.getName() or "")   # OSM spells it тайваны and тайвны


def bus_line(net, westbound):
    """Peace Ave from one end of the model to the other."""
    peace = [e for e in net.getEdges() if is_peace(e) and e.getLaneNumber() >= 2]
    d = lambda e: e.getToNode().getCoord()[0] - e.getFromNode().getCoord()[0]
    peace = [e for e in peace if (d(e) < 0) == westbound]
    if westbound:
        a = max(peace, key=lambda e: e.getFromNode().getCoord()[0])
        b = min(peace, key=lambda e: e.getToNode().getCoord()[0])
    else:
        a = min(peace, key=lambda e: e.getFromNode().getCoord()[0])
        b = max(peace, key=lambda e: e.getToNode().getCoord()[0])
    path, _ = net.getShortestPath(a, b)
    if not path:
        raise SystemExit(f"no bus path {'WB' if westbound else 'EB'}")
    return path


def stop_on(path, node, far_side):
    """(edge, start, end) of a 60 m stop in the kerb lane just before / just after node."""
    idx = next(i for i, e in enumerate(path) if e.getToNode().getID() == node.getID())
    if not far_side:
        e = path[idx]
        return e, max(0.0, e.getLength() - 75), max(10.0, e.getLength() - 15)
    for e in path[idx + 1:]:
        if e.getLength() >= 50:
            return e, 10.0, min(e.getLength() - 5, 70.0)
    raise SystemExit(f"no far-side edge after {node.getID()}")


def bus_file(netf, tag, far_side):
    net = sumolib.net.readNet(netf)
    lines, stops = [], []
    for name, west, jid in (("WB", True, "J13"), ("EB", False, "J01")):
        path = bus_line(net, west)
        x, y = net.convertLonLat2XY(J[jid][1], J[jid][0])
        node = min((e.getToNode() for e in path), key=lambda n: math.dist(n.getCoord(), (x, y)))
        if math.dist(node.getCoord(), (x, y)) > 60:
            raise SystemExit(f"bus line {name} does not pass {jid}")
        e, s, t = stop_on(path, node, far_side)
        sid = f"stop_{jid}_{'far' if far_side else 'near'}"
        stops.append(f'    <busStop id="{sid}" lane="{e.getID()}_0" startPos="{s:.1f}" endPos="{t:.1f}"/>')
        lines.append(f'    <flow id="bus{name}" type="bus" begin="0" end="3600" '
                     f'period="{3600 / BUS_PER_HOUR:.1f}" route="r{name}" departLane="first">\n'
                     f'        <stop busStop="{sid}" duration="{DWELL}"/>\n    </flow>')
        lines.insert(0, f'    <route id="r{name}" edges="{" ".join(x.getID() for x in path)}"/>')
    add = f"{OUT}/{tag}.stops.add.xml"
    rou = f"{OUT}/{tag}.bus.rou.xml"
    open(add, "w").write("<additional>\n" + "\n".join(stops) + "\n</additional>\n")
    open(rou, "w").write("<routes>\n" + "\n".join(lines) + "\n</routes>\n")
    return add, rou


def sample_trips(scale):
    """Keep each trip with probability `scale` (seeded), so all scenarios see the same trips."""
    out = f"{OUT}/trips-{int(scale * 100)}.xml"
    rng = random.Random(42)
    root = ET.parse(TRIPS).getroot()
    for t in list(root.findall("trip")):
        if rng.random() > scale:
            root.remove(t)
    ET.ElementTree(root).write(out)
    return out, len(root.findall("trip"))


def optimise(netf, routes, tag):
    tls, off = f"{OUT}/{tag}.tls.add.xml", f"{OUT}/{tag}.offsets.add.xml"
    run(["python3", f"{TOOLS}/tlsCycleAdaptation.py", "-n", netf, "-r", routes, "-b", "0",
         "-y", "3", "-a", "2", "--min-cycle", "60", "--max-cycle", "150", "-o", tls])
    run(["python3", f"{TOOLS}/tlsCoordinator.py", "-n", netf, "-r", routes, "-a", tls, "-o", off])
    return [tls, off]


def simulate(job):
    tag, netf, routes, adds, seed, n_trips = job
    stats = f"{OUT}/{tag}-s{seed}.stats.xml"
    run(["sumo", "-n", netf, "-r", routes, "-a", ",".join(adds), "--end", str(END),
         "--step-length", STEP, "--seed", str(seed), "--time-to-teleport", "300",
         "--no-step-log", "--no-warnings", "--collision.action", "warn",
         "--statistic-output", stats, "--duration-log.statistics"])
    r = ET.parse(stats).getroot()
    v, t, tp = r.find("vehicles"), r.find("vehicleTripStatistics"), r.find("teleports")
    safety = r.find("safety")
    return {"trips_demanded": n_trips + 2 * BUS_PER_HOUR,
            "trips_completed": int(t.get("count")),
            "not_entered": int(v.get("loaded")) - int(v.get("inserted")),
            "avg_delay_s": round(float(t.get("timeLoss")), 1),
            "avg_speed_kmh": round(float(t.get("speed")) * 3.6, 1),
            "gridlock_teleports": int(tp.get("total")),
            "collisions": int(safety.get("collisions")) if safety is not None else -1}


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    vtypes = f"{OUT}/vtypes.add.xml"
    open(vtypes, "w").write(VTYPES)
    open(f"{OUT}/edge-types.txt", "w").write(TYPE_WEIGHTS)

    print("building nets ...", flush=True)
    nets = {"base": build("base", False), "boxed": build("boxed", True)}
    cw = loop_edges(sumolib.net.readNet(nets["boxed"]))
    nets["loop"] = build("loop", True, ["--remove-edges.explicit", ",".join(cw)], removed=cw)
    print(f"  clockwise loop removes {len(cw)} edges", flush=True)

    scen = {  # name: (net, far_side_stops, optimise_signals)
        "W0 today": ("base", False, False),
        "W1 box kept clear": ("boxed", False, False),
        "W2 far-side bus stops": ("base", True, False),
        "W3 box + far-side": ("boxed", True, False),
        "W4 W3 + signal timing": ("boxed", True, True),
        "W5 W4 + clockwise loop": ("loop", True, True),
    }
    jobs, meta = [], []
    for scale in SCALES:
        trips, n = sample_trips(scale)
        for name, (nk, far, opt) in scen.items():
            tag = f"d{int(scale * 100)}-{name.split()[0]}"
            routes = f"{OUT}/{tag}.rou.xml"
            run(["duarouter", "-n", nets[nk], "--route-files", trips, "-o", routes,
                 "--ignore-errors", "--no-warnings", "--seed", "42"])
            stops, bus = bus_file(nets[nk], tag, far)
            adds = [vtypes, stops] + (optimise(nets[nk], routes, tag) if opt else [])
            for seed in SEEDS:
                jobs.append((tag, nets[nk], f"{routes},{bus}", adds, seed, n))
                meta.append({"demand_share": scale, "trips_per_hour": n, "scenario": name, "seed": seed})
    print(f"running {len(jobs)} simulations ...", flush=True)
    with ProcessPoolExecutor(max_workers=int(os.environ.get("WHATIF_JOBS", "6"))) as ex:
        results = list(ex.map(simulate, jobs))
    rows = [{**m, **r} for m, r in zip(meta, results)]
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    # summary: mean over seeds
    print(f"\n{'demand':>6} {'scenario':<26} {'delay s':>8} {'done %':>7} {'gridlock':>8} {'collis.':>7}")
    for scale in SCALES:
        for name in scen:
            rs = [r for r in rows if r["demand_share"] == scale and r["scenario"] == name]
            m = lambda k: sum(r[k] for r in rs) / len(rs)
            print(f"{int(scale * 100):>5}% {name:<26} {m('avg_delay_s'):>8.0f} "
                  f"{100 * m('trips_completed') / rs[0]['trips_demanded']:>6.0f}% "
                  f"{m('gridlock_teleports'):>8.0f} {m('collisions'):>7.0f}")
    print("Saved", RES)


if __name__ == "__main__":
    main()
