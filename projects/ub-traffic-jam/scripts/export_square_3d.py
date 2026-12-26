#!/usr/bin/env python3
"""Re-run study scenarios and save every vehicle, pedestrian and signal round Sukhbaatar Square for
the 3D viewer (03-solution-simulation/square-3d/). Same nets, routes, plans and step as the studies.

Run inside the SUMO Docker image from the project folder, after study_system_package.py and
study_police.py (city-3d/buildings.json is needed for the map):
  python3 scripts/export_square_3d.py map            roads, crossings, signals, bridges, buildings
  python3 scripts/export_square_3d.py K0 [seed=1]    one run: K0 today, B1 package, B3 package with
                                                     30 % fewer cars, C7 package + bus lane + officer
Writes data/*.js (base64 in a script tag, so index.html also opens straight from disk).
"""
import array
import base64
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.append(os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools"))
import sumolib  # noqa: E402

D = "03-solution-simulation/output/sw-se-package"
CITY = "03-solution-simulation/city-3d"
OUT = "03-solution-simulation/square-3d/data"
BOX = (2560, 1080, 3700, 2150)          # net metres
C = ((BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2)
T0, T1 = 600, 1500                      # simulated seconds kept (minutes 10-25)
J = {"J13": (2984, 1357), "J16": (3248, 1407)}
SCEN = {
    "K0": ("today-at-grade", "vtypes.add.xml", False),
    "B1": ("boxed-bridges", "vtypes.add.xml", True),
    "B3": ("boxed-bridges", "vtypes.add.xml", True),
    "C7": ("bus-bridges", "vtypes-bus.add.xml", True),
}


def near(pts, m=30):
    return any(BOX[0] - m <= x <= BOX[2] + m and BOX[1] - m <= y <= BOX[3] + m for x, y in pts)


def loc(pts):
    return [round(v, 2) for x, y in pts for v in (x - C[0], y - C[1])]


def write(name, obj):
    os.makedirs(OUT, exist_ok=True)
    p = f"{OUT}/{name}.js"
    with open(p, "w") as f:
        f.write(f"(window.SQ=window.SQ||{{}})[{json.dumps(name)}]=" + json.dumps(obj, separators=(",", ":"), ensure_ascii=False) + ";")
    print(p, f"{os.path.getsize(p) / 1e6:.1f} MB", flush=True)


def roads(netname):
    net = sumolib.net.readNet(f"{D}/{netname}.net.xml", withInternal=True)
    out = {"lanes": [], "walks": [], "cross": [], "nodes": [], "heads": []}
    for e in net.getEdges():
        fn = e.getFunction()
        if fn in ("internal", "walkingarea"):
            continue
        for ln in e.getLanes():
            sh = ln.getShape()
            if not near(sh):
                continue
            if fn == "crossing":
                out["cross"].append([ln.getWidth(), loc(sh)])
            elif ln.allows("pedestrian") and not ln.allows("passenger") and not ln.allows("bus"):
                out["walks"].append([ln.getWidth(), loc(sh)])
            else:
                left = ln.getIndex() < e.getLaneNumber() - 1      # has another lane on its left
                out["lanes"].append([ln.getWidth(), int(left), int(ln.allows("bus") and not ln.allows("passenger")), loc(sh)])
    for n in net.getNodes():
        sh = n.getShape()
        if len(sh) >= 3 and near(sh):
            out["nodes"].append(loc(sh))
    for tl in net.getTrafficLights():
        seen = {}
        for inc, _o, idx in tl.getConnections():
            if inc.getID().startswith(":"):
                continue
            seen.setdefault(inc.getID(), (inc, []))[1].append(idx)
        for inc, idx in seen.values():
            (xa, ya), (xb, yb) = inc.getShape()[-2:]
            if near([(xb, yb)], 0):
                out["heads"].append([tl.getID(), sorted(idx), *loc([(xb, yb)]), round(math.atan2(yb - ya, xb - xa), 3), inc.getWidth()])
    return net, out


def crossings(netname):
    s = open(f"{D}/{netname}.net.xml").read()
    return {m.group(1): [tuple(map(float, p.split(",")[:2])) for p in m.group(2).split()]
            for m in re.finditer(r'<edge id="(:[^"]+_c\d+)" function="crossing".*?shape="([^"]+)"', s, re.S)}


def export_map():
    nets = {}
    for n in ("today-at-grade", "boxed-bridges", "bus-bridges"):
        net, nets[n] = roads(n)
    grade, br = crossings("boxed-at-grade"), crossings("boxed-bridges")
    bridges = [loc(s) for k, s in grade.items() if k not in br and near(s, 0)]
    # buildings: city-3d local metres -> lon/lat -> net metres (the net is UTM, slightly rotated)
    meta, b = json.load(open(f"{CITY}/meta.json")), json.load(open(f"{CITY}/buildings.json"))
    lon0, lat0 = meta["origin"]
    src = open("scripts/build_city_3d.py").read()
    ky = float(re.search(r"^KY\s*=\s*([\d_.]+)", src, re.M).group(1))
    kx = math.cos(math.radians(lat0)) * 111_320.0
    conv = lambda x, y: net.convertLonLat2XY(lon0 + x / kx, lat0 + y / ky)  # noqa: E731
    blds, ci, x, y = [], 0, 0, 0
    for i in range(b["n"]):
        ring = []
        for _ in range(b["ring"][i]):
            x += b["coords"][ci]; y += b["coords"][ci + 1]; ci += 2
            ring.append((x / 10, y / 10))
        if abs(ring[0][0]) > 1500 or abs(ring[0][1]) > 1500:
            continue
        pts = [conv(*p) for p in ring]
        if all(BOX[0] <= px <= BOX[2] and BOX[1] <= py <= BOX[3] for px, py in pts):
            blds.append([b["h"][i], b["names"][b["name"][i]], loc(pts)])
    write("map", {"half": [(BOX[2] - BOX[0]) / 2, (BOX[3] - BOX[1]) / 2], "nets": nets, "bridges": bridges, "buildings": blds,
                  "J": {k: loc([v]) for k, v in J.items()}, "square": loc([conv(0, 0)])})
    print(len(blds), "buildings", len(bridges), "bridges")


def export_run(key, seed):
    import libsumo as traci
    netname, vt, plans = SCEN[key]
    tag = f"{D}/d60-{key if key != 'C7' else 'C1'}"      # C7 = C1's files + the officer controller
    adds = [f"{D}/{vt}", f"{tag}.stops.add.xml"] + ([f"{tag}.{x}.add.xml" for x in ("tls", "sysoffsets", "j13")] if plans else [])
    routes = [f"{tag}.{x}" for x in ("rou.xml", "bus.rou.xml", "peds.rou.xml")]
    for f in adds + routes:
        assert os.path.exists(f), f
    traci.start(["sumo", "-n", f"{D}/{netname}.net.xml", "-r", ",".join(routes), "-a", ",".join(adds), "--end", str(T1 + 1),
                 "--step-length", "0.5", "--seed", str(seed), "--time-to-teleport", "300", "--no-step-log", "--no-warnings",
                 "--collision.action", "warn"])
    offs, lanes = [], []
    if key == "C7":
        import study_police as Q
        offs = [Q.Skipper(traci, i) for i in sorted(Q.P.corner_tls(f"{D}/{netname}.net.xml"))]
        lanes = sorted({ln for o in offs for pair in o.car.values() for ln in pair})
    heads = {h[0] for h in roads(netname)[1]["heads"]}
    cars, peds, nc, np_, tls, arrived, passed = array.array("h"), array.array("h"), [], [], {t: [] for t in heads}, [], []
    ids, types, pid, inside, last, done, through = {}, [], {}, {}, {}, 0, 0
    k = 0
    while traci.simulation.getTime() < T1:
        traci.simulationStep(); k += 1
        done += traci.simulation.getArrivedNumber()
        if k % 2:
            continue
        now = traci.simulation.getTime()
        if offs:
            q = {ln: traci.lane.getLastStepHaltingNumber(ln) for ln in lanes}
            occ = {ln: traci.lane.getLastStepOccupancy(ln) for ln in lanes}
            for o in offs:
                o.step(now, q, occ)
        n = m = 0
        for v in traci.vehicle.getIDList():
            x, y = traci.vehicle.getPosition(v)
            if not (BOX[0] <= x <= BOX[2] and BOX[1] <= y <= BOX[3]):
                inside.pop(v, None); last.pop(v, None); continue
            # through J13 / J16: was within 30 m of the corner, drove out (a teleport does not count)
            at = next((j for j, (a, b) in J.items() if math.hypot(x - a, y - b) < 30), None)
            if inside.get(v) and at != inside[v] and math.dist(last[v], (x, y)) < 30:
                through += 1
            inside[v], last[v] = at, (x, y)
            if now < T0:
                continue
            if v not in ids:
                ids[v] = len(types); types.append(1 if traci.vehicle.getTypeID(v) == "bus" else 0)
            sp = traci.vehicle.getSpeed(v)
            cars.extend((ids[v], round((x - C[0]) * 20), round((y - C[1]) * 20), round(traci.vehicle.getAngle(v) * 50), round(max(0, sp) * 100)))
            n += 1
        if now < T0:
            continue
        for p in traci.person.getIDList():
            x, y = traci.person.getPosition(p)
            if BOX[0] <= x <= BOX[2] and BOX[1] <= y <= BOX[3]:
                pid.setdefault(p, len(pid)); peds.extend((pid[p], round((x - C[0]) * 20), round((y - C[1]) * 20))); m += 1
        nc.append(n); np_.append(m); arrived.append(done); passed.append(through)
        for t in heads:
            tls[t].append(traci.trafficlight.getRedYellowGreenState(t))
    traci.close()
    assert sys.byteorder == "little"
    rle = {}
    for t, s in tls.items():                 # [second, state, second, state, ...]
        rle[t] = [z for i, a in enumerate(s) if i == 0 or s[i - 1] != a for z in (i, a)]
    b64 = lambda a: base64.b64encode(a.tobytes()).decode()  # noqa: E731
    write(key, {"net": netname, "t0": T0, "n": nc, "np": np_, "types": types, "cars": b64(cars), "peds": b64(peds),
                "tls": rle, "arrived": arrived, "passed": passed})
    print(key, "vehicles in view", nc[0], "->", nc[-1], "| through J13+J16", passed[0], "->", passed[-1], "| trips done", arrived[-1], flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "map":
        export_map()
    else:
        export_run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)
