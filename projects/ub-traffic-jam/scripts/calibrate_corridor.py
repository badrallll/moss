#!/usr/bin/env python3
"""Peace Ave corridor, calibration step 1: global demand level.

Runs probe vehicles along the measured routes (data/observed/peace-ave-traveltimes.csv)
inside the "today" model (base.net.xml: fixed 90 s signals, box blocked), at several
demand levels, and compares their travel times with the measured typical times.

Run inside the SUMO Docker image from the project folder:
  python3 scripts/calibrate_corridor.py            # default sweep
  CAL_FACTORS=0.3,0.5 python3 scripts/calibrate_corridor.py
Outputs: 03-solution-simulation/output/calibration/ (not in git)
         03-solution-simulation/results/calibration-demand-sweep.csv

Step 2 options (driver behaviour), all optional:
  CAL_SEEDS=1,2,3                 run every factor with each seed
  CAL_VTYPE="minGap=1.5;tau=0.8"  attributes for all cars (default vType and probes)
  CAL_SUMO_ARGS="--ignore-junction-blocker 20"   extra sumo options
  CAL_TAG=c1                      label for file names and the results column "config"

Demand at factor f = each vehicle of the corridor study's medium demand (10,286 trips/h)
kept with probability f, so the origin-destination pattern stays the same.
"""
import csv
import math
import os
import random
import statistics
import subprocess
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

sys.path.append(os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools"))
import sumolib  # noqa: E402

SRC = "03-solution-simulation/output/corridor"
NET = os.environ.get("CAL_NET", f"{SRC}/base.net.xml")
BASE_ROUTES = os.environ.get("CAL_ROUTES", f"{SRC}/medium.rou.xml")
OBS = "data/observed/peace-ave-traveltimes.csv"
OUT = "03-solution-simulation/output/calibration"
RES = os.environ.get("CAL_RES", "03-solution-simulation/results/calibration-demand-sweep.csv")
FACTORS = [float(x) for x in os.environ.get("CAL_FACTORS", "0.02,0.2,0.3,0.4,0.5,0.6,0.8,1.0").split(",")]
END = 5400            # 1 h demand + 30 min
PROBE_EVERY = 60      # s between probe departures per route
WINDOW = (900, 3300)  # probe departures counted (skip 15 min warm-up)
SEEDS = [int(x) for x in os.environ.get("CAL_SEEDS", os.environ.get("CAL_SEED", "42")).split(",")]
VTYPE = dict(kv.split("=", 1) for kv in os.environ.get("CAL_VTYPE", "").split(";") if kv)
EXTRA = os.environ.get("CAL_SUMO_ARGS", "").split()
TAG = os.environ.get("CAL_TAG", "")
WORKERS = int(os.environ.get("CAL_WORKERS", "4"))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"FAILED: {' '.join(cmd)}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r.stdout


def snap(net, latlon, heading_east):
    """Nearest passenger edge to a point whose direction matches the travel direction."""
    lat, lon = map(float, latlon.split(","))
    x, y = net.convertLonLat2XY(lon, lat)
    best = None
    for e, d in net.getNeighboringEdges(x, y, 60):
        if not e.allows("passenger"):
            continue
        (x0, y0), (x1, y1) = e.getShape()[0], e.getShape()[-1]
        dx, dy = x1 - x0, y1 - y0
        if abs(dx) < abs(dy) or (dx > 0) != heading_east or e.getType().endswith("_link"):
            continue   # keep to the east-west main road, not side streets or slip roads
        if best is None or d < best[1]:
            best = (e, d)
    if best is None:
        raise SystemExit(f"no edge near {latlon}")
    return best[0]


def main_road_path(a, b):
    """Shortest path that avoids slip roads (*_link) and 1-lane edges, so probes drive
    the corridor's through lanes the way the measured route does."""
    import heapq
    dist, prev, seen = {a: a.getLength()}, {}, set()
    heap = [(a.getLength(), a.getID(), a)]
    while heap:
        d, _, e = heapq.heappop(heap)
        if e in seen:
            continue
        seen.add(e)
        if e == b:
            break
        for nxt, conns in e.getOutgoing().items():
            if nxt != b and (nxt.getType().endswith("_link") or
                             (nxt.getLaneNumber() < 2 and nxt.getLength() > 0.5)):
                continue
            if not nxt.allows("passenger") or not conns:
                continue
            nd = d + nxt.getLength()
            if nd < dist.get(nxt, math.inf):
                dist[nxt], prev[nxt] = nd, e
                heapq.heappush(heap, (nd, nxt.getID(), nxt))
    if b not in prev and a != b:
        return None
    path = [b]
    while path[-1] != a:
        path.append(prev[path[-1]])
    return path[::-1]


def probe_routes(net):
    routes = {}
    with open(OBS) as f:
        for r in csv.DictReader(f):
            if r["usable"] != "yes" or r["route_id"] in routes:
                continue
            east = r["direction"] == "EB"
            a, b = snap(net, r["origin_latlon"], east), snap(net, r["destination_latlon"], east)
            path = main_road_path(a, b)
            if not path:
                raise SystemExit(f"no path for {r['route_id']}")
            length = sum(e.getLength() for e in path)
            routes[r["route_id"]] = {"edges": [e.getID() for e in path], "length": length,
                                     "obs_len": float(r["distance_m"])}
    return routes


def make_demand(f, seed, routes):
    rnd = random.Random(seed)
    tree = ET.parse(BASE_ROUTES)
    root = tree.getroot()
    for v in list(root.findall("vehicle")):
        if rnd.random() >= f:
            root.remove(v)
    root.insert(0, ET.Element("vType", id="probe", color="1,0,0", **VTYPE))
    if VTYPE:   # redefine SUMO's default car type, used by every non-probe vehicle
        root.insert(0, ET.Element("vType", id="DEFAULT_VEHTYPE", **VTYPE))
    for i, (rid, r) in enumerate(routes.items()):
        root.insert(len(root.findall("vType")) + i, ET.Element("route", id=f"probe_{rid}", edges=" ".join(r["edges"])))
    flows = [ET.Element("flow", id=f"probe_{rid}", type="probe", route=f"probe_{rid}",
                        begin="0", end=str(WINDOW[1]), period=str(PROBE_EVERY),
                        departLane="best", departSpeed="max") for rid in routes]
    # vehicles must stay sorted by depart: put flows (begin 0) before the vehicles
    first = next((i for i, el in enumerate(root) if el.tag == "vehicle"), len(root))
    for i, fl in enumerate(flows):
        root.insert(first + i, fl)
    path = f"{OUT}/demand{TAG}-{f:.2f}-s{seed}.rou.xml"
    tree.write(path)
    return path, sum(1 for _ in root.findall("vehicle"))


def simulate(args):
    f, seed, routes = args
    rou, n = make_demand(f, seed, routes)
    ti = f"{OUT}/tripinfo{TAG}-{f:.2f}-s{seed}.xml"
    run(["sumo", "-n", NET, "-r", rou, "--end", str(END), "--seed", str(seed), *EXTRA,
         "--time-to-teleport", "300", "--no-step-log", "--no-warnings",
         "--tripinfo-output", ti, "--tripinfo-output.write-unfinished"])
    times = {rid: [] for rid in routes}
    teleported = {rid: 0 for rid in routes}
    for t in ET.parse(ti).getroot().iter("tripinfo"):
        vid = t.get("id")
        if not vid.startswith("probe_"):
            continue
        rid = vid.split(".")[0][len("probe_"):]
        dep = float(t.get("depart"))
        if not (WINDOW[0] <= dep <= WINDOW[1]):
            continue
        dur = float(t.get("duration"))
        if float(t.get("arrival", -1)) < 0:   # unfinished at END: lower bound
            dur = END - dep
        times[rid].append(dur)
        if t.get("vaporized") or int(t.get("teleports", "0") or 0):
            teleported[rid] += 1
    return f, seed, n, times, teleported


def main():
    os.makedirs(OUT, exist_ok=True)
    net = sumolib.net.readNet(NET)
    routes = probe_routes(net)
    for rid, r in routes.items():
        print(f"{rid}: model path {r['length']:.0f} m vs measured {r['obs_len']:.0f} m, {len(r['edges'])} edges")
    obs = {}
    with open(OBS) as f:
        for r in csv.DictReader(f):
            if r["usable"] == "yes":
                obs[(r["route_id"], r["depart_local"])] = float(r["typical_s"])
    rows = []
    jobs = [(f, s, routes) for f in FACTORS for s in SEEDS]
    with ProcessPoolExecutor(max_workers=min(WORKERS, len(jobs))) as ex:
        for f, seed, n, times, tele in ex.map(simulate, jobs):
            for rid in routes:
                ts = times[rid]
                med = statistics.median(ts) if ts else math.nan
                row = {"config": TAG or "default", "seed": seed, "factor": f, "trips_per_h": round(n * 3600 / 3600), "route": rid,
                       "probes": len(ts), "probes_teleported": tele[rid],
                       "sim_median_s": round(med) if ts else "", "sim_p85_s": round(sorted(ts)[int(0.85 * (len(ts) - 1))]) if ts else "",
                       "obs_0830_s": obs.get((rid, "08:30")), "obs_1800_s": obs.get((rid, "18:00")),
                       "obs_0300_s": obs.get((rid, "03:00"))}
                for k in ("0830", "1800", "0300"):
                    o = row[f"obs_{k}_s"]
                    row[f"err_{k}_pct"] = round(100 * (med - o) / o) if o and ts else ""
                rows.append(row)
                print(f"{TAG or 'default'} s{seed} f={f:<4} trips/h={row['trips_per_h']:<6} {rid} sim {row['sim_median_s']:>5}s "
                      f"(n={len(ts)}, tele={tele[rid]})  obs 08:30 {row['obs_0830_s']:.0f} "
                      f"18:00 {row['obs_1800_s']:.0f} 03:00 {row['obs_0300_s']:.0f}")
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    with open(RES, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print("Saved", RES)


if __name__ == "__main__":
    main()
