#!/usr/bin/env python3
"""What-if: fix the corridor as a system instead of one junction at a time (2026-12-22).

Background (sw-se-package.md): fixing J16 moved the jam to J13; fixing J13 (K7) moved it to J05.
Of the model's 32 signal programs only J13 used split phasing, so the guessed plans are not the
broad problem; the jam moves to whichever junction is next. This study applies the same fixes
to every junction at once, and adds fewer cars.

Model v2 with pedestrians round the square (600 people/h per crossing), as sw-se-package.

  B0 today (= K0)
  B1 system package: box kept clear on every junction, far-side bus stops, every signal re-timed
     to its traffic (SUMO tlsCycleAdaptation, Webster) and coordinated as a green wave
     (tlsCoordinator), J13 new plan (study_j13_rephase.py), square footbridges
  B2 B1 with 15 % fewer cars
  B3 B1 with 30 % fewer cars
  B4 today with 30 % fewer cars (demand alone, no junction work)
Fewer cars = the same trips, thinned with the same seed (as demand-v2). Buses and walkers unchanged.
Trips done is a share of each scenario's own demand; vehicles through J13/J16 and gridlock are counts.

Run inside the SUMO Docker image from the project folder, after study_sw_se_package.py:
  python3 scripts/study_system_package.py
Output: 03-solution-simulation/results/system-package.csv (+ output/sw-se-package/)
"""
import csv
import os
import re
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import study_sw_se_package as P  # noqa: E402
import study_j13_rephase as J  # noqa: E402

W, S, OUT = P.W, P.S, P.OUT
RES = os.environ.get("SYS_RES", "03-solution-simulation/results/system-package.csv")
NETS = {"today": f"{OUT}/today-at-grade.net.xml", "system": f"{OUT}/boxed-bridges.net.xml"}


def walk_groups(nk):
    sets = S.classify(f"{OUT}/{'today' if nk == 'today' else 'boxed'}-at-grade.net.xml")
    return [sets["south"], sets["north"], sets["side"]] if nk == "today" else [sets["side"]]


def system_signals(netf, routes, tag, j13_file):
    """Every program re-timed by demand, then offsets for a green wave, then J13's new plan."""
    tls = f"{OUT}/{tag}.tls.add.xml"
    off = f"{OUT}/{tag}.sysoffsets.add.xml"
    W.run(["python3", f"{W.TOOLS}/tlsCycleAdaptation.py", "-n", netf, "-r", routes, "-b", "0",
           "-y", "3", "-a", "2", "--min-cycle", "60", "--max-cycle", "120", "-o", tls])
    W.run(["python3", f"{W.TOOLS}/tlsCoordinator.py", "-n", netf, "-r", routes, "-a", tls, "-o", off])
    j13_id = re.search(r'tlLogic id="([^"]+)"', open(j13_file).read()).group(1)
    j13_off = next((el.get("offset") for el in ET.parse(off).getroot() if el.get("id") == j13_id), "0")
    j13 = f"{OUT}/{tag}.j13.add.xml"
    open(j13, "w").write(re.sub(r'offset="[^"]*"', f'offset="{j13_off}"', open(j13_file).read(), count=1))
    return [tls, off, j13]          # J13 plan loaded last, so it replaces the re-timed J13 program


def main():
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    j13_file = J.j13_program()
    scen = {  # name: (net, car factor, system fixes)
        "B1 system package": ("system", 1.0, True),
        "B2 B1, 15 % fewer cars": ("system", 0.85, True),
        "B3 B1, 30 % fewer cars": ("system", 0.70, True),
        "B4 today, 30 % fewer cars": ("today", 0.70, False),
    }
    jobs, meta = [], []
    for scale in W.SCALES:
        for name, (nk, factor, sysfix) in scen.items():
            netf = NETS[nk]
            trips, n = W.sample_trips(round(scale * factor, 3))
            tag = f"d{int(scale * 100)}-{name.split()[0]}"
            routes = f"{OUT}/{tag}.rou.xml"
            W.run(["duarouter", "-n", netf, "--route-files", trips, "-o", routes,
                   "--ignore-errors", "--no-warnings", "--seed", "42"])
            stops, bus = W.bus_file(netf, tag, sysfix)
            S.fix_stops(stops, netf)
            pf, _ = S.ped_file(netf, tag, walk_groups(nk), P.PEDS)
            adds = [f"{OUT}/vtypes.add.xml", stops] + (system_signals(netf, routes, tag, j13_file) if sysfix else [])
            corners = P.corner_edges(netf)
            for seed in W.SEEDS:
                jobs.append((tag, netf, f"{routes},{bus},{pf}", adds, seed, n, corners))
                meta.append({"demand_share": scale, "car_factor": factor, "trips_per_hour": n,
                             "scenario": name, "seed": seed})
    print(f"running {len(jobs)} simulations ...", flush=True)
    with ProcessPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(P.simulate, jobs))
    rows = [{**m, **r} for m, r in zip(meta, res)]
    # B0 = K0 rows from the J13/J16 study
    k0 = [r for r in csv.DictReader(open(P.RES)) if r["scenario"] == "K0 today"]
    b0 = [{**{k: r.get(k) for k in rows[0]}, "car_factor": 1.0, "scenario": "B0 today"} for r in k0]
    rows = b0 + rows
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(f"\n{'cars':>4} {'scenario':<28} {'delay':>6} {'done':>12} {'gridlk':>6} {'J13/h':>6} {'J16/h':>6}")
    for scale in W.SCALES:
        for name in ["B0 today", *scen]:
            rs = [r for r in rows if float(r["demand_share"]) == scale and r["scenario"] == name]
            m = lambda k: sum(float(r[k]) for r in rs) / len(rs)  # noqa: E731
            done = [round(100 * float(r["trips_completed"]) / float(r["trips_demanded"])) for r in rs]
            print(f"{int(scale * 100):>3}% {name:<28} {m('avg_delay_s'):>6.0f} {sum(done) / len(done):>4.0f}% "
                  f"{str(done):>9} {m('gridlock_teleports'):>6.0f} {m('J13_veh_per_h'):>6.0f} {m('J16_veh_per_h'):>6.0f}")
    print("Saved", RES)


if __name__ == "__main__":
    main()
