#!/usr/bin/env python3
"""Sukhbaatar Square ring study: compare signal / junction-management scenarios in SUMO.

Run inside the SUMO Docker image from the project folder:
  python3 scripts/study_square.py
Outputs: 03-solution-simulation/output/square/ (nets, routes, raw stats, not in git)
         03-solution-simulation/results/sukhbaatar-square.csv (summary)

Demand is SYNTHETIC (random trips mostly entering at the area's edge) at three levels,
because no traffic counts exist yet. Results compare designs; they are not a forecast.
"""
import csv
import os
import subprocess
import xml.etree.ElementTree as ET

TOOLS = os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools")
OSM = "data/raw/ub.osm"
# Other areas: set STUDY_OUT, STUDY_RES, STUDY_BOX, STUDY_SCALE (demand multiplier), STUDY_LEVELS
OUT = os.environ.get("STUDY_OUT", "03-solution-simulation/output/square")
RES = os.environ.get("STUDY_RES", "03-solution-simulation/results/sukhbaatar-square.csv")
# study area (lon_min, lat_min, lon_max, lat_max); default: Sukhbaatar Square + ~400-500 m
BOX = os.environ.get("STUDY_BOX", "106.9100,47.9135,106.9245,47.9255")
_SCALE = float(os.environ.get("STUDY_SCALE", "1"))
_LEVELS = os.environ.get("STUDY_LEVELS", "low,medium,high").split(",")
# seconds between trips -> 3600/5143/7200 per h at scale 1
LEVELS = {k: round(v / _SCALE, 4) for k, v in {"low": 1.0, "medium": 0.7, "high": 0.5}.items() if k in _LEVELS}
SEED = 42
# STUDY_ARTERIAL=1: trips start/end mostly on main roads (realistic for a corridor), not side streets
ARTERIAL = os.environ.get("STUDY_ARTERIAL") == "1"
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
END = 5400          # 1 h of demand + 30 min to clear

COMMON = ["--osm-files", OSM, "--keep-edges.in-geo-boundary", BOX,
          "--geometry.remove", "--roundabouts.guess", "--junctions.join",
          "--tls.guess-signals", "--tls.discard-simple", "--tls.join",
          "--keep-edges.by-vclass", "passenger", "--remove-edges.isolated",
          "--tls.cycle.time", "90", "--tls.yellow.time", "3", "--no-turnarounds.tls"]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"FAILED: {' '.join(cmd)}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r.stdout


def net(name, tls_type, keep_clear):
    path = f"{OUT}/{name}.net.xml"
    run(["netconvert", *COMMON, "--tls.default-type", tls_type,
         "--default.junctions.keep-clear", str(keep_clear).lower(), "-o", path])
    return path


def optimise(netf, routes, tag):
    """Webster cycle/splits with 2 s all-red, then green-wave offsets."""
    tls = f"{OUT}/{tag}.tls.add.xml"
    off = f"{OUT}/{tag}.offsets.add.xml"
    run(["python3", f"{TOOLS}/tlsCycleAdaptation.py", "-n", netf, "-r", routes, "-b", "0",
         "-y", "3", "-a", "2", "--min-cycle", "60", "--max-cycle", "150", "-o", tls])
    run(["python3", f"{TOOLS}/tlsCoordinator.py", "-n", netf, "-r", routes, "-a", tls, "-o", off])
    return [tls, off]


def simulate(netf, routes, adds, tag):
    stats = f"{OUT}/{tag}.stats.xml"
    cmd = ["sumo", "-n", netf, "-r", routes, "--end", str(END), "--seed", str(SEED),
           "--time-to-teleport", "300", "--no-step-log", "--no-warnings",
           "--statistic-output", stats, "--duration-log.statistics"]
    if adds:
        cmd += ["-a", ",".join(adds)]
    run(cmd)
    r = ET.parse(stats).getroot()
    v, t, ts = r.find("vehicles"), r.find("vehicleTripStatistics"), r.find("teleports")
    loaded, inserted = int(v.get("loaded")), int(v.get("inserted"))
    return {"trips_demanded": loaded, "trips_completed": int(t.get("count")),
            "not_entered": loaded - inserted, "gridlock_teleports": int(ts.get("total")),
            "avg_trip_s": round(float(t.get("duration")), 1),
            "avg_delay_s": round(float(t.get("timeLoss")), 1),
            "avg_speed_kmh": round(float(t.get("speed")) * 3.6, 1)}


def main():
    os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.dirname(RES), exist_ok=True)
    nets = {"base": net("base", "static", False),      # today: fixed 90 s, cars block the box
            "boxed": net("boxed", "static", True),     # box junction enforced
            "actuated": net("actuated", "actuated", True)}
    rows = []
    for level, period in LEVELS.items():
        routes = f"{OUT}/{level}.rou.xml"
        extra = []
        if ARTERIAL:
            open(f"{OUT}/edge-types.txt", "w").write(TYPE_WEIGHTS)
            extra = ["--edge-type-file", f"{OUT}/edge-types.txt"]
        run(["python3", f"{TOOLS}/randomTrips.py", "-n", nets["base"], "-o", f"{OUT}/{level}.trips.xml",
             "-r", routes, "-b", "0", "-e", "3600", "-p", str(period), "--fringe-factor", "20",
             "--min-distance", "300", "--seed", str(SEED), "--validate", *extra])
        scen = {
            "S0 today (fixed 90 s, box blocked)": (nets["base"], []),
            "S1 Webster timing + all-red + green wave": (nets["base"], optimise(nets["base"], routes, f"{level}-base")),
            "S2 box junction enforced": (nets["boxed"], []),
            "S3 S1 + S2": (nets["boxed"], optimise(nets["boxed"], routes, f"{level}-boxed")),
            "S4 actuated signals + box enforced": (nets["actuated"], []),
        }
        for name, (n, adds) in scen.items():
            res = simulate(n, routes, adds, f"{level}-{name.split()[0]}")
            rows.append({"demand": level, "trips_per_hour": round(3600 / period), "scenario": name, **res})
            print(f"{level:<7} {name:<42} delay {res['avg_delay_s']:>6}s  speed {res['avg_speed_kmh']:>5} km/h  "
                  f"done {res['trips_completed']}/{res['trips_demanded']}  gridlock {res['gridlock_teleports']}")
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("Saved", RES)


if __name__ == "__main__":
    main()
