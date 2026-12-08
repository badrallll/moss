#!/usr/bin/env python3
"""Sukhbaatar Square: geometric options (left-turn bans, one-way loop) on top of the best
signal setup (S3: Webster timing + all-red + green wave + yellow box).

Run inside the SUMO Docker image from the project folder, after study_square.py:
  python3 scripts/study_square_geometry.py
Output: 03-solution-simulation/results/sukhbaatar-square-geometry.csv
"""
import csv
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from study_square import COMMON, LEVELS, OUT, SEED, TOOLS, optimise, run, simulate  # noqa: E402

sys.path.append(TOOLS)
import sumolib  # noqa: E402

RES = os.environ.get("STUDY_GEO_RES", "03-solution-simulation/results/sukhbaatar-square-geometry.csv")
CORNERS = {"SW": (47.91677, 106.91625), "SE": (47.91716, 106.91980),
           "NE": (47.92222, 106.91844), "NW": (47.92208, 106.91555)}
# sides of the square other than Peace Ave, in clockwise order
SIDES = [("NW", "NE"), ("NE", "SE"), ("SW", "NW")]


def build(name, extra):
    path = f"{OUT}/{name}.net.xml"
    run(["netconvert", *COMMON, "--tls.default-type", "static",
         "--default.junctions.keep-clear", "true", *extra, "-o", path])
    return path


def corner_nodes(net):
    out = {}
    for k, (lat, lon) in CORNERS.items():
        x, y = net.convertLonLat2XY(lon, lat)
        out[k] = min((n for n in net.getNodes() if n.getType() == "traffic_light"),
                     key=lambda n: math.dist(n.getCoord(), (x, y)))
    return out


def left_turn_bans(net, corners, removed=(), name="leftbans"):
    """Connection deletes for every left turn and U-turn at the four corners
    (skipping connections on edges that another option removes)."""
    removed = set(removed)
    lines = []
    for n in corners.values():
        for c in n.getConnections():
            if c.getDirection() in ("l", "L", "t") and not {c.getFrom().getID(), c.getTo().getID()} & removed:
                lines.append(f'    <delete from="{c.getFrom().getID()}" to="{c.getTo().getID()}" '
                             f'fromLane="{c.getFromLane().getIndex()}" toLane="{c.getToLane().getIndex()}"/>')
    path = f"{OUT}/{name}.con.xml"
    open(path, "w").write("<connections>\n" + "\n".join(sorted(set(lines))) + "\n</connections>\n")
    return path, len(set(lines))


def side_edges(net, corners, clockwise):
    """Edges running along the W, N, E sides against the loop direction -> remove them."""
    remove = []
    for a, b in SIDES:
        pa, pb = corners[a].getCoord(), corners[b].getCoord()
        if not clockwise:
            pa, pb = pb, pa
        vx, vy = pb[0] - pa[0], pb[1] - pa[1]
        L2 = vx * vx + vy * vy
        for e in net.getEdges():
            f, t = e.getFromNode().getCoord(), e.getToNode().getCoord()
            ok = True
            for p in (f, t):  # both ends on the side segment (within 30 m)
                u = ((p[0] - pa[0]) * vx + (p[1] - pa[1]) * vy) / L2
                d = abs((p[0] - pa[0]) * vy - (p[1] - pa[1]) * vx) / math.sqrt(L2)
                ok &= -0.05 <= u <= 1.05 and d <= 30
            if ok and ((t[0] - f[0]) * vx + (t[1] - f[1]) * vy) < 0:
                remove.append(e.getID())
    return remove


def main():
    base = sumolib.net.readNet(f"{OUT}/boxed.net.xml", withConnections=True)
    corners = corner_nodes(base)
    print("corners:", {k: n.getID() for k, n in corners.items()})
    bans, nb = left_turn_bans(base, corners)
    cw, ccw = side_edges(base, corners, True), side_edges(base, corners, False)
    print(f"left/U-turn connections banned: {nb}; clockwise removes {len(cw)} edges; anticlockwise removes {len(ccw)}")
    nets = {
        "S0 today": (f"{OUT}/base.net.xml", False),
        "S3 timing + box (reference)": (f"{OUT}/boxed.net.xml", True),
        "G1 S3 + left-turn bans at 4 corners": (build("g1", ["-x", bans]), True),
        "G2 S3 + one-way loop clockwise": (build("g2", ["--remove-edges.explicit", ",".join(cw)]), True),
        "G3 S3 + one-way loop anticlockwise": (build("g3", ["--remove-edges.explicit", ",".join(ccw)]), True),
        "G4 S3 + left bans + clockwise loop": (build("g4", ["-x", left_turn_bans(base, corners, cw, "leftbans-cw")[0],
                                                             "--remove-edges.explicit", ",".join(cw)]), True),
    }
    rows = []
    for level in LEVELS:
        trips = f"{OUT}/{level}.trips.xml"
        for name, (netf, opt) in nets.items():
            tag = f"{level}-{name.split()[0]}"
            routes = f"{OUT}/{tag}.geo.rou.xml"
            run(["duarouter", "-n", netf, "--route-files", trips, "-o", routes, "--ignore-errors",
                 "--no-warnings", "--seed", str(SEED)])
            adds = optimise(netf, routes, tag + "-geo") if opt else []
            res = simulate(netf, routes, adds, tag + "-geo")
            res["trips_demanded"] = sum(1 for line in open(trips) if "<trip " in line)
            rows.append({"demand": level, "trips_per_hour": round(3600 / LEVELS[level]), "scenario": name, **res})
            print(f"{level:<7} {name:<40} delay {res['avg_delay_s']:>6}s speed {res['avg_speed_kmh']:>5} "
                  f"done {res['trips_completed']}/{res['trips_demanded']} gridlock {res['gridlock_teleports']}", flush=True)
    with open(RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("Saved", RES)


if __name__ == "__main__":
    main()
