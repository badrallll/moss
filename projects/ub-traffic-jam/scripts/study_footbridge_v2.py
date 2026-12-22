#!/usr/bin/env python3
"""What-if: pedestrian footbridges over Peace Ave at the two mid-block crossings (2026-12-22).

Both crossing lights restored in model v2 (build_corridor_v2.py SIGNAL_JUNCTIONS) sit at a
side street, so the light serves two things: people crossing Peace Ave and cars from the side
street. A footbridge removes the first, not the second:
  west site ~106.9024 E: Namnansuren St (Сайн ноён хан Намнансүрэнгийн гудамж)
  east site ~106.9064 E: Tserendorj St (Хичээнгүй сайд Цэрэндоржийн гудамж)

The model has no pedestrians. People crossing are represented by a minimum side-phase green.
To separate "footbridge" from "smarter signal", the control (F1) is already demand-actuated:

  F0 today            fixed 90 s programs, 42 s Peace Ave / 42 s side street (as in W0)
  F1 actuated, no bridge  side phase 25-42 s (25 s = time to walk across ~25 m of Peace Ave)
  F2 bridge west      west site side phase 5-42 s (only as long as side-street cars need), east as F1
  F3 bridge east      east site 5-42 s, west as F1
  F4 both bridges     both sites 5-42 s
Peace Ave phase is 20-80 s in F1-F4. Other junctions, buses and boxes as W0 in study_whatif_v2.py
(box not kept clear, near-side bus stops).

Bridge benefit = F2/F3/F4 vs F1; F1 vs F0 is the effect of actuation alone.
Not modelled: people who keep crossing at grade under the bridge, longer walks, cost.

Run inside the SUMO Docker image from the project folder:
  python3 scripts/study_footbridge_v2.py
Output: 03-solution-simulation/results/footbridge-v2.csv (+ output/footbridge-v2/, not in git)
"""
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import study_whatif_v2 as W  # noqa: E402
from build_corridor_v2 import SIGNAL_JUNCTIONS, TYPE_WEIGHTS  # noqa: E402

W.OUT = OUT = "03-solution-simulation/output/footbridge-v2"
RES = os.environ.get("FOOTBRIDGE_RES", "03-solution-simulation/results/footbridge-v2.csv")
sumolib = W.sumolib
SITES = dict(zip(("west", "east"), SIGNAL_JUNCTIONS.values()))
PED_MIN, BRIDGE_MIN, SIDE_MAX = 25, 5, 42
MAIN_MIN, MAIN_MAX = 20, 80


def site_programs(net):
    """{site: [TLS objects]} for the signal programs controlling each crossing site."""
    out = {}
    for site, ids in SITES.items():
        # a program controls the site if any of its links leaves one of the site's nodes
        tls = {t.getID(): t for t in net.getTrafficLights()
               if any(inl.getEdge().getToNode().getID() in ids for inl, _, _ in t.getConnections())}
        if not tls:
            raise SystemExit(f"no signal program found for {site} site {ids}")
        out[site] = list(tls.values())
    return out


def is_main(edge):
    return W.is_peace(edge) or edge.getLaneNumber() >= 3


def actuated(tls, side_min):
    """Copy of the static program as an actuated one; side-street phase min = side_min."""
    links = {}
    for inl, _, idx in tls.getConnections():
        links.setdefault(idx, is_main(inl.getEdge()))
    prog = tls.getPrograms()["0"]
    phases = prog.getPhases()
    rows = []
    for p in phases:
        st, dur = p.state, p.duration
        if "y" in st:
            rows.append(f'        <phase duration="{dur:g}" state="{st}"/>')
            continue
        side_green = sum(1 for i, c in enumerate(st) if c in "Gg" and not links.get(i, True))
        main_red = sum(1 for i, c in enumerate(st) if c == "r" and links.get(i, False))
        if side_green and main_red:
            lo, hi = side_min, SIDE_MAX
        else:
            lo, hi = MAIN_MIN, MAIN_MAX
        rows.append(f'        <phase duration="{dur:g}" minDur="{lo}" maxDur="{hi}" state="{st}"/>')
    return (f'    <tlLogic id="{tls.getID()}" type="actuated" programID="fb" offset="0">\n'
            '        <param key="detector-gap" value="2.0"/>\n'
            + "\n".join(rows) + "\n    </tlLogic>")


def tls_file(net, tag, bridges):
    if bridges is None:          # F0: leave the static programs
        return []
    progs = site_programs(net)
    body = [actuated(t, BRIDGE_MIN if site in bridges else PED_MIN)
            for site, ts in progs.items() for t in ts]
    f = f"{OUT}/{tag}.tls.add.xml"
    open(f, "w").write("<additional>\n" + "\n".join(body) + "\n</additional>\n")
    return [f]


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    vtypes = f"{OUT}/vtypes.add.xml"
    open(vtypes, "w").write(W.VTYPES)
    open(f"{OUT}/edge-types.txt", "w").write(TYPE_WEIGHTS)
    print("building net ...", flush=True)
    netf = W.build("base", False)
    net = sumolib.net.readNet(netf, withPrograms=True)
    for site, ts in site_programs(net).items():
        print(f"  {site}: programs {[t.getID() for t in ts]}", flush=True)

    scen = {  # name: bridged sites (None = static today)
        "F0 today": None,
        "F1 actuated, no bridge": (),
        "F2 bridge west": ("west",),
        "F3 bridge east": ("east",),
        "F4 both bridges": ("west", "east"),
    }
    jobs, meta = [], []
    for scale in W.SCALES:
        trips, n = W.sample_trips(scale)
        tag0 = f"d{int(scale * 100)}"
        routes = f"{OUT}/{tag0}.rou.xml"
        W.run(["duarouter", "-n", netf, "--route-files", trips, "-o", routes,
               "--ignore-errors", "--no-warnings", "--seed", "42"])
        stops, bus = W.bus_file(netf, tag0, False)
        for name, bridges in scen.items():
            tag = f"{tag0}-{name.split()[0]}"
            adds = [vtypes, stops] + tls_file(net, tag, bridges)
            for seed in W.SEEDS:
                jobs.append((tag, netf, f"{routes},{bus}", adds, seed, n))
                meta.append({"demand_share": scale, "trips_per_hour": n, "scenario": name, "seed": seed})
    print(f"running {len(jobs)} simulations ...", flush=True)
    with ProcessPoolExecutor(max_workers=int(os.environ.get("WHATIF_JOBS", "6"))) as ex:
        results = list(ex.map(W.simulate, jobs))
    rows = [{**m, **r} for m, r in zip(meta, results)]
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(f"\n{'demand':>6} {'scenario':<24} {'delay s':>8} {'done %':>7} {'gridlock':>8} {'collis.':>7}")
    for scale in W.SCALES:
        for name in scen:
            rs = [r for r in rows if r["demand_share"] == scale and r["scenario"] == name]
            m = lambda k: sum(r[k] for r in rs) / len(rs)
            print(f"{int(scale * 100):>5}% {name:<24} {m('avg_delay_s'):>8.0f} "
                  f"{100 * m('trips_completed') / rs[0]['trips_demanded']:>6.0f}% "
                  f"{m('gridlock_teleports'):>8.0f} {m('collisions'):>7.0f}")
    print("Saved", RES)


if __name__ == "__main__":
    main()
