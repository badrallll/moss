#!/usr/bin/env python3
"""Build a side-by-side browser animation of the Sukhbaatar Square scenarios.

Run inside the SUMO Docker image from the project folder, after study_square.py:
  python3 scripts/export_animation.py [demand=medium] [minutes=30]
Output: 03-solution-simulation/output/square/animation.html (open in any browser)
"""
import base64
import json
import os
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET

sys.path.append(os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools"))
import sumolib  # noqa: E402

OUT = os.environ.get("STUDY_OUT", "03-solution-simulation/output/square")
LEVEL = sys.argv[1] if len(sys.argv) > 1 else "medium"
END = 60 * int(sys.argv[2]) if len(sys.argv) > 2 else 1800
STEP = 2  # seconds between frames
SCEN = {
    "S0": ("Today: fixed 90 s, cars block the box", "base", []),
    "S1": ("S1: optimised timing + all-red + green wave", "base", [f"{LEVEL}-base.tls.add.xml", f"{LEVEL}-base.offsets.add.xml"]),
    "S2": ("S2: yellow box enforced", "boxed", []),
    "S3": ("S3: optimised timing + yellow box", "boxed", [f"{LEVEL}-boxed.tls.add.xml", f"{LEVEL}-boxed.offsets.add.xml"]),
    "S4": ("S4: actuated signals + yellow box", "actuated", []),
    # geometric options (from study_square_geometry.py; own routes per network)
    "G2": ("G2: one-way loop clockwise + timing + box", "g2", [f"{LEVEL}-G2-geo.tls.add.xml", f"{LEVEL}-G2-geo.offsets.add.xml"], f"{LEVEL}-G2.geo.rou.xml"),
    "G4": ("G4: left-turn bans + clockwise loop + timing + box", "g4", [f"{LEVEL}-G4-geo.tls.add.xml", f"{LEVEL}-G4-geo.offsets.add.xml"], f"{LEVEL}-G4.geo.rou.xml"),
}


def fcd(key, netname, adds, routes=None):
    path = f"{OUT}/{LEVEL}-{key}.fcd.xml"
    cmd = ["sumo", "-n", f"{OUT}/{netname}.net.xml", "-r", f"{OUT}/{routes or LEVEL + '.rou.xml'}", "--end", str(END),
           "--seed", "42", "--time-to-teleport", "300", "--no-step-log", "--no-warnings",
           "--fcd-output", path, "--device.fcd.period", str(STEP)]
    if adds:
        cmd += ["-a", ",".join(f"{OUT}/{a}" for a in adds)]
    subprocess.run(cmd, check=True, capture_output=True)
    frames = []
    for _, el in ET.iterparse(path, events=("end",)):
        if el.tag == "timestep":
            buf = bytearray()
            for v in el.findall("vehicle"):
                buf += struct.pack("<hhB", int(float(v.get("x"))), int(float(v.get("y"))),
                                   min(255, int(float(v.get("speed")) * 3.6)))
            frames.append(base64.b64encode(bytes(buf)).decode())
            el.clear()
    os.remove(path)
    return frames


def main():
    net = sumolib.net.readNet(f"{OUT}/base.net.xml")
    roads = []
    for e in net.getEdges():
        w = len(e.getLanes())
        roads.append([w, [[round(x), round(y)] for x, y in e.getShape()]])
    tls = [[round(c) for c in n.getCoord()] for n in net.getNodes() if n.getType() == "traffic_light"]
    xmin, ymin, xmax, ymax = net.getBoundary()
    data = {"bbox": [xmin, ymin, xmax, ymax], "roads": roads, "tls": tls, "step": STEP,
            "level": LEVEL, "scen": {}}
    for k, (label, netname, adds, *routes) in SCEN.items():
        if not os.path.exists(f"{OUT}/{netname}.net.xml"):
            continue
        print("simulating", k, flush=True)
        data["scen"][k] = {"label": label, "frames": fcd(k, netname, adds, *routes)}
    html = open("scripts/animation_template.html", encoding="utf-8").read()
    out = f"{OUT}/animation.html"
    open(out, "w", encoding="utf-8").write(html.replace("/*DATA*/null", json.dumps(data, separators=(",", ":"))))
    print("Saved", out, f"{os.path.getsize(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
