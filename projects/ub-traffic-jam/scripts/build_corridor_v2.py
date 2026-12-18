#!/usr/bin/env python3
"""Peace Ave corridor model v2: error-checking fixes before calibration.

Changes from v1 (output/corridor/base.net.xml):
  1. Signals OSM has but v1 dropped: mid-block lights with pedestrian crossings on Peace Ave
     between J05 and J13. netconvert's --tls.discard-simple removes lights that are not at a
     real junction; we force them back with --tls.set.
  2. Model area extended west: v1 ended ~300 m west of J05, so through traffic arriving
     from the west was missing. v2 starts ~1.3 km west of J05.
  3. Lane-to-turn fixes at J16 from 03-solution-simulation/j16-lanes.con.xml (if present).

Run inside the SUMO Docker image from the project folder:
  python3 scripts/build_corridor_v2.py
Outputs: 03-solution-simulation/output/corridor-v2/ (base.net.xml, medium.rou.xml), not in git.
Then calibrate with:
  CAL_NET=03-solution-simulation/output/corridor-v2/base.net.xml \
  CAL_ROUTES=03-solution-simulation/output/corridor-v2/medium.rou.xml python3 scripts/calibrate_corridor.py
"""
import os
import subprocess
import sys

TOOLS = os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools")
sys.path.append(TOOLS)
import sumolib  # noqa: E402

OSM = "data/raw/ub.osm"
OUT = "03-solution-simulation/output/corridor-v2"
# v1 box: 106.8935,47.9095,106.9450,47.9255. West edge moved from 106.8935 to 106.8800.
BOX = os.environ.get("V2_BOX", "106.8800,47.9095,106.9450,47.9255")
CON = "03-solution-simulation/j16-lanes.con.xml"

# OSM nodes tagged traffic_signals / crossing=traffic_signals on Peace Ave between J05 and J13
# that v1 turned into unsignalled (priority) junctions. Found by comparing OSM with v1 (2026-12-18).
# Not forced (tried 2026-12-18): crossing lights 8420678186 / 8420520244 right beside J13. As
# separate 90 s programs 50 m from J13 they gridlock the square; in reality they are likely
# run with J13. Revisit when J13's real signal plan is known.
MISSING_SIGNALS = {}
# Signals whose OSM nodes netconvert merges away: set on the model junctions instead
# (both carriageways of Peace Ave at each site; checked by name in the v2 net).
SIGNAL_JUNCTIONS = {
    "Peace Ave ~106.9024 E (lights + crossing)": ["cluster_10617396671_2442338388", "305120749"],
    "Peace Ave ~106.9064 E (lights + crossing, Tserendorj St)": ["4038646299", "395217440"],
}

COMMON = ["--osm-files", OSM, "--keep-edges.in-geo-boundary", BOX,
          "--geometry.remove", "--roundabouts.guess", "--junctions.join",
          "--tls.guess-signals", "--tls.discard-simple", "--tls.join",
          "--keep-edges.by-vclass", "passenger", "--remove-edges.isolated",
          "--tls.cycle.time", "90", "--tls.yellow.time", "3", "--no-turnarounds.tls",
          "--tls.default-type", "static", "--default.junctions.keep-clear", "false",
          "--output.street-names"]
TYPE_WEIGHTS = """highway.trunk 20
highway.trunk_link 5
highway.primary 20
highway.primary_link 5
highway.secondary 10
highway.secondary_link 3
highway.tertiary 3
highway.unclassified 0.5
highway.residential 0.1
highway.living_street 0.05
highway.service 0.05
"""
PERIOD = 0.35   # s between trips = 10,286 trips/h, same as v1 medium (0.7 / STUDY_SCALE 2.0)
SEED = 42


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"FAILED: {' '.join(cmd)}\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    return r.stdout + r.stderr


def main():
    os.makedirs(OUT, exist_ok=True)
    netf = f"{OUT}/base.net.xml"
    forced = sum(MISSING_SIGNALS.values(), [])
    cmd = ["netconvert", *COMMON, *(["--tls.set", ",".join(forced)] if forced else []), "-o", netf]
    log = run(cmd)
    # second pass: lights on junctions whose OSM signal nodes were merged away;
    # each site's two carriageways share one program
    ids = ",".join(sum(SIGNAL_JUNCTIONS.values(), []))
    log += run(["netconvert", "-s", netf, "--tls.set", ids, "--tls.join", "--tls.join-dist", "60",
                "--tls.cycle.time", "90", "--tls.yellow.time", "3", "-o", netf]
               + (["--connection-files", CON] if os.path.exists(CON) else []))
    open(f"{OUT}/netconvert.log", "w").write(log)

    open(f"{OUT}/edge-types.txt", "w").write(TYPE_WEIGHTS)
    run(["python3", f"{TOOLS}/randomTrips.py", "-n", netf, "-o", f"{OUT}/medium.trips.xml",
         "-r", f"{OUT}/medium.rou.xml", "-b", "0", "-e", "3600", "-p", str(PERIOD),
         "--fringe-factor", "20", "--min-distance", "300", "--seed", str(SEED), "--validate",
         "--edge-type-file", f"{OUT}/edge-types.txt"])

    net = sumolib.net.readNet(netf)
    print(f"v2 net: {len(net.getEdges())} edges, {len(net.getTrafficLights())} signal programs")
    for label, ids in {**MISSING_SIGNALS, **SIGNAL_JUNCTIONS}.items():
        x, y = None, None
        for n in net.getNodes():
            if n.getID() in ids or any(i in n.getID().split("_") for i in ids):
                x, y = n.getCoord()
                print(f"  {label}: node {n.getID()} type={n.getType()}")
                break
        if x is None:
            print(f"  {label}: NOT FOUND in net (removed by netconvert)")


if __name__ == "__main__":
    main()
