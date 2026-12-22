#!/usr/bin/env python3
"""What-if: a Facebook commenter's idea for J13/J16, tested on top of the system package (2026-12-22).

  "That crossroads is way too big for one yellow square. Reduce the lanes first, add islands
   between the lanes for pedestrians, make hard-wall bus lanes."

All at 60 % car demand, 600 people/h per crossing round Sukhbaatar Square, seeds 1-3, with the
system package of study_system_package.py (box clear everywhere, far-side stops, every signal
re-timed + green wave, new J13 plan).

  C1  B1 + hard-separated bus lane: Peace Ave kerb lane bus-only both ways, cars never in it
      (study_buslane_v2 tagging; square footbridges as in B1)
  C2  C1 + smaller J13/J16: every approach or inner edge within 45 m of the corner that has 3+
      car lanes loses one (the flares to 4-5 lanes at the stop line). netconvert redraws the
      junction smaller, so cars take less time to cross it.
  C2g C2 without footbridges: all crossings at grade, no islands (reference for C3)
  C3  C2g + pedestrian islands on every crossing round the square
  C4  C3 with 30 % fewer cars (compare B3)

Islands are approximated: SUMO's guessed crossings span the whole road, and splitting them needs
redrawn geometry. With an island a walker is in a given car stream's path for half the crossing
time, so C3 doubles walkers' speed (1.39 -> 2.8 m/s). Walkers only exist round the square, so this
changes nothing else. Read C3 as an upper bound of what islands give cars.

Run inside the SUMO Docker image from the project folder, after study_system_package.py:
  python3 scripts/study_lanes_islands.py
Output: 03-solution-simulation/results/lanes-islands.csv
"""
import csv
import math
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import study_sw_se_package as P  # noqa: E402  (sets W.OUT to the sw-se-package folder)
import study_buslane_v2 as B  # noqa: E402
import study_j13_rephase as J  # noqa: E402
import study_system_package as Y  # noqa: E402

W, S, OUT = P.W, P.S, P.OUT
RES = os.environ.get("LANES_RES", "03-solution-simulation/results/lanes-islands.csv")
SCALE = 0.6


def smaller(base, name):
    """base with one car lane fewer on every edge near J13/J16 that has 3+ car lanes."""
    net = P.sumolib.net.readNet(base)
    pts = [net.convertLonLat2XY(W.SQUARE[k][1], W.SQUARE[k][0]) for k in P.CORNERS]
    rows = []
    for e in net.getEdges():
        if not e.allows("passenger") or e.getLength() > 100:
            continue
        if min(math.dist(e.getToNode().getCoord(), p) for p in pts) >= 45:
            continue
        car = sum(1 for ln in e.getLanes() if ln.allows("passenger"))
        if car >= 3:
            rows.append((e.getID(), e.getLaneNumber() - 1))
    # Plain round trip: patching numLanes on a .net.xml drops the turns of the removed lane
    # (a hidden turn ban); guessing them again adds turns the real road bans. So keep the list.
    import re
    pre = f"{OUT}/{name}-plain"
    W.run(["netconvert", "-s", base, "--plain-output-prefix", pre])
    cut = dict(rows)
    edg = open(f"{pre}.edg.xml").read()
    for i, n in cut.items():
        edg, k = re.subn(rf'(<edge id="{re.escape(i)}"[^>]*?numLanes=")\d+(")', rf"\g<1>{n}\2", edg)
        assert k == 1, i
        # lane-level attributes of the removed (highest) lane
        edg = re.sub(rf'(<edge id="{re.escape(i)}".*?</edge>)',
                     lambda m: re.sub(rf'\s*<lane index="{n}"[^>]*?(/>|>.*?</lane>)', "", m.group(1), flags=re.S),
                     edg, count=1, flags=re.S)
    open(f"{pre}.edg.xml", "w").write(edg)
    # keep every original turn: a turn from (or into) the removed lane moves to the next lane in
    def remap(ln):
        m = re.search(r'from="([^"]+)" to="([^"]+)" fromLane="(\d+)" toLane="(\d+)"', ln)
        if not m:
            return ln
        f, t, fl, tl = m.group(1), m.group(2), int(m.group(3)), int(m.group(4))
        fl = min(fl, cut[f] - 1) if f in cut else fl
        tl = min(tl, cut[t] - 1) if t in cut else tl
        return ln[:m.start()] + f'from="{f}" to="{t}" fromLane="{fl}" toLane="{tl}"' + ln[m.end():]
    seen, con = set(), []
    for ln in map(remap, open(f"{pre}.con.xml")):
        key = re.search(r'from="[^"]+" to="[^"]+" fromLane="\d+" toLane="\d+"', ln)
        if key and key.group(0) in seen:
            continue
        seen.add(key.group(0) if key else None)
        con.append(ln)
    open(f"{pre}.con.xml", "w").write("".join(con))
    out = f"{OUT}/{name}.net.xml"
    W.run(["netconvert", "-n", f"{pre}.nod.xml", "-e", f"{pre}.edg.xml", "-x", f"{pre}.con.xml",
           "-t", f"{pre}.typ.xml", *S.TLS_OPTS, "-o", out]
          )
    print(f"  {name}: {len(rows)} edges lose a lane: {rows}", flush=True)
    return out


def ped_nets(base, name):
    at = S.ped_net(base, f"{name}-at-grade")
    sets = S.classify(at)
    br = S.ped_net(base, f"{name}-bridges", [(n, e) for _, n, e in sets["south"] + sets["north"]])
    return at, br, sets


def main():
    print(f"tagged {B.tag_bus_lanes()} Peace Ave ways with a bus lane", flush=True)
    bus = B.build_net("bus-boxed", True, True)
    small = smaller(bus, "bus-small")
    nets = {}
    nets["bus"] = ped_nets(bus, "bus")
    nets["small"] = ped_nets(small, "small")
    vt = f"{OUT}/vtypes-bus.add.xml"
    open(vt, "w").write(B.VTYPES_BUS)
    vt_isl = f"{OUT}/vtypes-bus-islands.add.xml"
    open(vt_isl, "w").write(B.VTYPES_BUS.replace(
        "</additional>", '    <vType id="DEFAULT_PEDTYPE" vClass="pedestrian" desiredMaxSpeed="2.8" maxSpeed="2.8"/>\n</additional>'))

    scen = {  # name: (net key, at grade?, car factor, islands)
        "C1 B1 + bus lane": ("bus", False, 1.0, False),
        "C2 C1 + smaller J13/J16": ("small", False, 1.0, False),
        "C2g C2 at grade, no bridges": ("small", True, 1.0, False),
        "C3 C2g + islands": ("small", True, 1.0, True),
        "C4 C3, 30 % fewer cars": ("small", True, 0.7, True),
    }
    jobs, meta = [], []
    for name, (nk, at_grade, factor, islands) in scen.items():
        at, br, sets = nets[nk]
        netf = at if at_grade else br
        groups = [sets["south"], sets["north"], sets["side"]] if at_grade else [sets["side"]]
        tag = f"d{int(SCALE * 100)}-{name.split()[0]}"
        trips, n = W.sample_trips(round(SCALE * factor, 3))
        routes = f"{OUT}/{tag}.rou.xml"
        W.run(["duarouter", "-n", netf, "--route-files", trips, "-o", routes,
               "--ignore-errors", "--no-warnings", "--seed", "42"])
        stops, busf = W.bus_file(netf, tag, True)
        S.fix_stops(stops, netf)
        pf, _ = S.ped_file(netf, tag, groups, P.PEDS)
        J.NET = netf
        j13 = J.j13_program()
        j13_own = f"{OUT}/{tag}.j13plan.add.xml"
        shutil.copy(j13, j13_own)
        adds = [vt_isl if islands else vt, stops] + Y.system_signals(netf, routes, tag, j13_own)
        corners = P.corner_edges(netf)
        for seed in W.SEEDS:
            jobs.append((tag, netf, f"{routes},{busf},{pf}", adds, seed, n, corners))
            meta.append({"demand_share": SCALE, "car_factor": factor, "trips_per_hour": n,
                         "scenario": name, "seed": seed})
    print(f"running {len(jobs)} simulations ...", flush=True)
    with ProcessPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(P.simulate, jobs))
    rows = [{**m, **r} for m, r in zip(meta, res)]
    ref = [r for r in csv.DictReader(open(Y.RES)) if float(r["demand_share"]) == SCALE
           and r["scenario"] in ("B0 today", "B1 system package", "B3 B1, 30 % fewer cars")]
    rows = [{k: r.get(k) for k in rows[0]} for r in ref] + rows
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(f"\n{'scenario':<30} {'delay':>6} {'done':>14} {'gridlk':>6} {'J13/h':>6} {'J16/h':>6} {'peds':>6}")
    for name in dict.fromkeys(r["scenario"] for r in rows):
        rs = [r for r in rows if r["scenario"] == name]
        m = lambda k: sum(float(r[k] or 0) for r in rs) / len(rs)  # noqa: E731
        done = [round(100 * float(r["trips_completed"]) / float(r["trips_demanded"])) for r in rs]
        print(f"{name:<30} {m('avg_delay_s'):>6.0f} {sum(done) / len(done):>4.0f}% {str(done):>9} "
              f"{m('gridlock_teleports'):>6.0f} {m('J13_veh_per_h'):>6.0f} {m('J16_veh_per_h'):>6.0f} {m('peds_done'):>6.0f}")
    print("Saved", RES)


if __name__ == "__main__":
    main()
