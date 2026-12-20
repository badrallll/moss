#!/usr/bin/env python3
"""Peace Ave bus lane in corridor model v2 (2026-12-20).

Peace Ave's first (kerb) lane is bus-only, all day, both directions, along the whole avenue;
cameras fine cars that use it (Badral, 2026-12-20). OpenStreetMap tags it on only 17 ways and
model v2 ignored lane access, so cars could use every lane.

This script tags the kerb lane of every Peace Ave way as bus-only in a copy of the OSM data,
builds the v2 network with --osm.lane-access, and compares at 60 % demand (3 seeds):

  L0 no bus lane         cars use every lane (model v2 so far; also "lane not enforced")
  L1 bus lane            kerb lane bus-only, kept clear (today, with cameras)
  L2 L1 + box            + junction boxes kept clear
  L3 L1 + box + spread   + peak spread 60 -> 90 min
  L4 L1 + box + -20 %    + 20 % fewer cars

Run inside the SUMO Docker image from the project folder:
  python3 scripts/study_buslane_v2.py
Output: 03-solution-simulation/results/buslane-v2.csv
"""
import csv
import os
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import study_whatif_v2 as W  # noqa: E402
import study_demand_v2 as D  # noqa: E402

RES = os.environ.get("BUSLANE_RES", "03-solution-simulation/results/buslane-v2.csv")
SEEDS = [int(s) for s in os.environ.get("BUSLANE_SEEDS", "1,2,3").split(",")]
OSM_BUS = f"{W.OUT}/ub-buslane.osm"
REF = 0.6
VTYPES_BUS = W.VTYPES.replace('vClass="passenger" guiShape="bus"', 'vClass="bus" guiShape="bus"')


def lanes_of(t, key):
    try:
        return int(t.get(key, ""))
    except ValueError:
        return None


def tag_bus_lanes():
    """Copy of the OSM file with the kerb lane of every Peace Ave way bus-only."""
    tree = ET.parse(W.OSM)
    n = 0
    for way in tree.getroot().iter("way"):
        tags = {c.get("k"): c for c in way.findall("tag")}
        t = {k: c.get("v") for k, c in tags.items()}
        if "тайв" not in t.get("name", "") or t.get("highway") not in ("trunk", "primary", "secondary"):
            continue
        for k in [k for k in tags if "bus" in k and "lanes" in k]:
            way.remove(tags[k])

        def add(k, v):
            ET.SubElement(way, "tag", k=k, v=v)
        total = lanes_of(t, "lanes")
        if t.get("oneway") in ("yes", "1", "-1"):
            if total and total >= 2:
                add("bus:lanes", "|".join(["yes"] * (total - 1) + ["designated"])); n += 1
        else:
            fw = lanes_of(t, "lanes:forward") or (total // 2 if total and total >= 4 else None)
            bw = lanes_of(t, "lanes:backward") or (total - fw if total and fw else None)
            if fw and fw >= 2:
                add("bus:lanes:forward", "|".join(["yes"] * (fw - 1) + ["designated"])); n += 1
            if bw and bw >= 2:
                add("bus:lanes:backward", "|".join(["yes"] * (bw - 1) + ["designated"]))
    tree.write(OSM_BUS, encoding="utf-8", xml_declaration=True)
    return n


def build_net(name, keep_clear, bus_lane):
    common = list(W.V2_COMMON)
    if bus_lane:
        common[common.index("--osm-files") + 1] = OSM_BUS
        common.append("--osm.lane-access")
    saved = W.V2_COMMON
    W.V2_COMMON = common
    try:
        return W.build(name, keep_clear)
    finally:
        W.V2_COMMON = saved


SCEN = {  # name: (net key, demand share, spread, far-side stops)
    "L0 no bus lane (cars use it)": ("plain", REF, 1.0, False),
    "L1 bus lane kept clear (today)": ("bus", REF, 1.0, False),
    "L2 L1 + box kept clear": ("bus-boxed", REF, 1.0, False),
    "L3 L2 + peak spread 60->90 min": ("bus-boxed", REF, 1.5, False),
    "L4 L2 + 20% fewer cars": ("bus-boxed", REF * 0.8, 1.0, False),
}


def main():
    os.makedirs(W.OUT, exist_ok=True)
    print(f"tagged {tag_bus_lanes()} Peace Ave ways with a bus lane", flush=True)
    vtypes = f"{W.OUT}/vtypes-bus.add.xml"
    open(vtypes, "w").write(VTYPES_BUS)
    nets = {"plain": build_net("bl-plain", False, False),
            "bus": build_net("bl-bus", False, True),
            "bus-boxed": build_net("bl-bus-boxed", True, True)}
    import sumolib
    net = sumolib.net.readNet(nets["bus"])
    bus_only = [ln for e in net.getEdges() for ln in e.getLanes()
                if ln.allows("bus") and not ln.allows("passenger")]
    print(f"bus-only lanes in net: {len(bus_only)} ({sum(ln.getLength() for ln in bus_only) / 1000:.1f} km)", flush=True)

    jobs, meta = [], []
    for name, (nk, share, factor, far) in SCEN.items():
        tag = "bl-" + name.split()[0]
        trips, n = W.sample_trips(share)
        trips = D.spread(trips, factor, tag)
        routes = f"{W.OUT}/{tag}.rou.xml"
        W.run(["duarouter", "-n", nets[nk], "--route-files", trips, "-o", routes,
               "--ignore-errors", "--no-warnings", "--seed", "42"])
        n_routed = sum(1 for line in open(routes) if "<vehicle " in line)
        stops, bus = W.bus_file(nets[nk], tag, far)
        window = int(3600 * factor)
        txt = open(bus).read().replace('end="3600"', f'end="{window}"')
        open(bus, "w").write(txt)
        for seed in SEEDS:
            jobs.append((tag, nets[nk], f"{routes},{bus}", [vtypes, stops], seed, n,
                         2 * round(W.BUS_PER_HOUR * factor), window + D.CLEAR))
            meta.append({"scenario": name, "demand_share": round(share, 3), "spread": factor,
                         "routed_car_trips": n_routed, "seed": seed})
    print(f"running {len(jobs)} simulations ...", flush=True)
    with ProcessPoolExecutor(max_workers=int(os.environ.get("BUSLANE_JOBS", "6"))) as ex:
        results = list(ex.map(D.simulate, jobs))
    rows = [{**m, **r} for m, r in zip(meta, results)]
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(f"\n{'scenario':<36} {'delay s':>8} {'range':>11} {'done %':>7} {'gridlock':>8} {'routed':>7}")
    for name in SCEN:
        rs = [r for r in rows if r["scenario"] == name]
        d = [r["avg_delay_s"] for r in rs]
        done = [100 * r["trips_completed"] / (r["car_trips"] + r["bus_trips"]) for r in rs]
        print(f"{name:<36} {sum(d) / len(d):>8.0f} {min(d):>5.0f}-{max(d):<5.0f} "
              f"{sum(done) / len(done):>6.0f}% {sum(r['gridlock_teleports'] for r in rs) / len(rs):>8.0f} "
              f"{rs[0]['routed_car_trips']:>7}")
    print("Saved", RES)


if __name__ == "__main__":
    main()
