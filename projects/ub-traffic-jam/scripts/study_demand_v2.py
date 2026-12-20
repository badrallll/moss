#!/usr/bin/env python3
"""Demand-side what-ifs on corridor model v2, compared with junction fixes (2026-12-20).

Question: on Peace Ave, which helps more, fixing junctions or changing how many cars come
and when? See SOLUTION-MAP.md.

Reference demand is 60 % of 10,286 trips/h (100 % gridlocks every set-up; demand is not
calibrated yet). All runs: model v2, step 0.5 s, m2 drivers, buses as in study_whatif_v2.py.

Scenarios:
  D0 reference        60 % demand, today's junctions (fixed signals, box not kept clear, near-side stops)
  D1 -10 % cars       54 %  (e.g. parking prices, some work from home)
  D2 -20 % cars       48 %
  D3 -30 % cars       42 %  (the 2023 odd/even trial cut cars ~30 %)
  P1 peak spread      same 60 % trips spread over 90 min instead of 60 (staggered school/office hours)
  B1 mode shift       -15 % cars, +33 % buses (80/h instead of 60/h each way)
  J1 junction fixes   60 %, box kept clear + far-side stops (W3 in whatif-v2)
  C1 combined         J1 + P1 + -10 % cars

Run inside the SUMO Docker image from the project folder:
  python3 scripts/study_demand_v2.py
Output: 03-solution-simulation/results/demand-v2.csv
"""
import csv
import os
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import study_whatif_v2 as W  # noqa: E402

RES = os.environ.get("DEMAND_RES", "03-solution-simulation/results/demand-v2.csv")
SEEDS = [int(s) for s in os.environ.get("DEMAND_SEEDS", "1,2,3").split(",")]
REF = 0.6
CLEAR = 1800           # s after the last departure to let traffic clear

SCEN = {  # name: (demand share, net, far-side stops, spread factor, buses/h each way)
    "D0 reference": (REF, "base", False, 1.0, 60),
    "D1 -10% cars": (REF * 0.9, "base", False, 1.0, 60),
    "D2 -20% cars": (REF * 0.8, "base", False, 1.0, 60),
    "D3 -30% cars": (REF * 0.7, "base", False, 1.0, 60),
    "P1 peak spread 60->90 min": (REF, "base", False, 1.5, 60),
    "B1 mode shift (-15% cars, +33% buses)": (REF * 0.85, "base", False, 1.0, 80),
    "J1 junction fixes (box + far-side)": (REF, "boxed", True, 1.0, 60),
    "C1 J1 + P1 + -10% cars": (REF * 0.9, "boxed", True, 1.5, 60),
}


def spread(trips, factor, tag):
    if factor == 1.0:
        return trips
    out = f"{W.OUT}/{tag}.trips.xml"
    root = ET.parse(trips).getroot()
    for t in root.findall("trip"):
        t.set("depart", f"{float(t.get('depart')) * factor:.2f}")
    ET.ElementTree(root).write(out)
    return out


def simulate(job):
    tag, netf, routes, adds, seed, n_cars, n_bus, end = job
    stats = f"{W.OUT}/{tag}-s{seed}.stats.xml"
    W.run(["sumo", "-n", netf, "-r", routes, "-a", ",".join(adds), "--end", str(end),
           "--step-length", W.STEP, "--seed", str(seed), "--time-to-teleport", "300",
           "--no-step-log", "--no-warnings", "--collision.action", "warn",
           "--statistic-output", stats, "--duration-log.statistics"])
    r = ET.parse(stats).getroot()
    t, tp, safety = r.find("vehicleTripStatistics"), r.find("teleports"), r.find("safety")
    return {"car_trips": n_cars, "bus_trips": n_bus, "trips_completed": int(t.get("count")),
            "avg_delay_s": round(float(t.get("timeLoss")), 1),
            "avg_speed_kmh": round(float(t.get("speed")) * 3.6, 1),
            "gridlock_teleports": int(tp.get("total")),
            "collisions": int(safety.get("collisions")) if safety is not None else -1}


def main():
    os.makedirs(W.OUT, exist_ok=True)
    vtypes = f"{W.OUT}/vtypes.add.xml"
    open(vtypes, "w").write(W.VTYPES)
    nets = {}
    for name, keep in (("base", False), ("boxed", True)):
        path = f"{W.OUT}/{name}.net.xml"
        nets[name] = path if os.path.exists(path) else W.build(name, keep)
    jobs, meta = [], []
    for name, (share, nk, far, factor, bus_h) in SCEN.items():
        tag = "dm-" + name.split()[0]
        trips, n = W.sample_trips(share)
        trips = spread(trips, factor, tag)
        routes = f"{W.OUT}/{tag}.rou.xml"
        W.run(["duarouter", "-n", nets[nk], "--route-files", trips, "-o", routes,
               "--ignore-errors", "--no-warnings", "--seed", "42"])
        W.BUS_PER_HOUR = bus_h
        stops, bus = W.bus_file(nets[nk], tag, far)
        window = int(3600 * factor)
        txt = open(bus).read().replace('end="3600"', f'end="{window}"')
        open(bus, "w").write(txt)
        n_bus = 2 * round(bus_h * factor)
        for seed in SEEDS:
            jobs.append((tag, nets[nk], f"{routes},{bus}", [vtypes, stops], seed, n, n_bus, window + CLEAR))
            meta.append({"scenario": name, "demand_share": round(share, 3), "spread": factor,
                         "bus_per_hour": bus_h, "seed": seed})
    print(f"running {len(jobs)} simulations ...", flush=True)
    with ProcessPoolExecutor(max_workers=int(os.environ.get("DEMAND_JOBS", "6"))) as ex:
        results = list(ex.map(simulate, jobs))
    rows = [{**m, **r} for m, r in zip(meta, results)]
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(f"\n{'scenario':<40} {'delay s':>8} {'range':>11} {'done %':>7} {'gridlock':>8}")
    for name in SCEN:
        rs = [r for r in rows if r["scenario"] == name]
        d = [r["avg_delay_s"] for r in rs]
        done = [100 * r["trips_completed"] / (r["car_trips"] + r["bus_trips"]) for r in rs]
        print(f"{name:<40} {sum(d) / len(d):>8.0f} {min(d):>5.0f}-{max(d):<5.0f} "
              f"{sum(done) / len(done):>6.0f}% {sum(r['gridlock_teleports'] for r in rs) / len(rs):>8.0f}")
    print("Saved", RES)


if __name__ == "__main__":
    main()
