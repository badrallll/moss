#!/usr/bin/env python3
"""GIF: people crossing at street level today vs footbridges. From study_square_footbridges.py.

Default: Sukhbaatar Square side by side, bridges on the south (Peace Ave at J13/J16) and north
(Sambuu St) sides. With ALL=1: Peace Ave from Namnansuren St to the square, panes stacked, and the
round-1 mid-block bridges FB-W / FB-E (study_footbridge_v2.py) added too: their lights switch to
bridge mode (side-street phase 5-42 s, actuated) in the right/bottom pane.

Run inside the SUMO Docker image from the project folder, after that study:
  python3 scripts/make_footbridge_gif.py [demand=60] [peds=600] [seed=1] [minutes=30]
  ALL=1 python3 scripts/make_footbridge_gif.py ...
Output: 03-solution-simulation/output/square-footbridges/footbridges[-all]-<demand>-<peds>.gif
        + key-frame PNGs (copy the GIF to results/media/ to publish it)
"""
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

sys.path.append(os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools"))
import sumolib  # noqa: E402

D = "03-solution-simulation/output/square-footbridges"
DEM = sys.argv[1] if len(sys.argv) > 1 else "60"
PEDS = sys.argv[2] if len(sys.argv) > 2 else "600"
SEED = sys.argv[3] if len(sys.argv) > 3 else "1"
END = 60 * int(sys.argv[4]) if len(sys.argv) > 4 else 1800
EVERY = 4                                   # simulated seconds per frame
ALL = os.environ.get("ALL") == "1"
if ALL:   # Peace Ave from Namnansuren St (FB-W) to the square; panes stacked
    BOX, PANE = (1840, 1090, 3430, 2100), 1100
    SCEN = [("Q1", "today", "TODAY: lights at FB-W / FB-E, people cross at the square at street level"),
            ("Q4", "both", "ALL FOOTBRIDGES: FB-W, FB-E (round 1) + square south and north")]
else:     # the square + its corners, side by side
    BOX, PANE = (2790, 1215, 3420, 2100), 470
    SCEN = [("Q1", "today", "TODAY: people cross at street level"),
            ("Q4", "both", "FOOTBRIDGES south + north")]
MARGIN, HEAD, FOOT = 14, 50, 74
SUFFIX = "-all" if ALL else ""
STACK = ALL
TAG = lambda key: f"d{DEM}-{key}-{PEDS}"   # noqa: E731
CAPTION = f"{DEM}% car demand, {PEDS} people/h per crossing, seed {SEED}"
SUBTITLE = None
EXTRA = {}            # key -> extra additional files (signal plans) for that scenario
BRIDGE_REF = None     # net with the crossings at street level (default: first pane's net)
BRIDGE_PANES = {1}    # panes that get footbridges drawn
RUNNER = {}           # key -> function(sumo command list) for runs that need a TraCI controller
VTYPES = {}           # key -> vtypes file to use instead of vtypes.add.xml (bus vClass for bus lanes)
MORE_LABELS = {}      # name -> (x, y) in net metres, drawn like the corner labels
ROUND1 = {"FB-W": ((106.9024728, 47.9158172), (106.9024569, 47.9159026)),   # OSM zebra halves
          "FB-E": ((106.9064382, 47.9161589), (106.9064224, 47.9162375))}


def round1_tls(net):
    """Bridge-mode programs for the FB-W / FB-E lights on this net (as F4 in study_footbridge_v2)."""
    import study_footbridge_v2 as F
    F.OUT = D
    n = sumolib.net.readNet(f"{D}/{net}.net.xml", withPrograms=True)
    return F.tls_file(n, f"gif-{net}", ("west", "east"))


def fcd(key, net, extra=()):
    tag = TAG(key)
    path = f"{D}/{tag}{SUFFIX}.gif.fcd.xml"
    extra = [*extra, *EXTRA.get(key, [])]
    off = f"{D}/{tag}.offsets.add.xml"
    if os.path.exists(off):
        extra = [*extra, off]
    routes = ",".join(f"{D}/{tag}.{x}" for x in ("rou.xml", "bus.rou.xml", "peds.rou.xml"))
    (RUNNER[key] if key in RUNNER else lambda c: subprocess.run(c, check=True, capture_output=True))(["sumo", "-n", f"{D}/{net}.net.xml", "-r", routes,
                    "-a", ",".join([VTYPES.get(key, f"{D}/vtypes.add.xml"), f"{D}/{tag}.stops.add.xml", *extra]), "--end", str(END),
                    "--step-length", "0.5", "--seed", SEED, "--time-to-teleport", "300",
                    "--no-step-log", "--no-warnings", "--collision.action", "warn",
                    "--fcd-output", path, "--device.fcd.period", str(EVERY)])
    frames = []
    x0, y0, x1, y1 = BOX
    inside = lambda e: x0 <= float(e.get("x")) <= x1 and y0 <= float(e.get("y")) <= y1
    for _, el in ET.iterparse(path, events=("end",)):
        if el.tag == "timestep":
            cars = [(float(v.get("x")), float(v.get("y")), float(v.get("speed")) * 3.6,
                     v.get("type") == "bus") for v in el.findall("vehicle") if inside(v)]
            peds = [(float(p.get("x")), float(p.get("y"))) for p in el.findall("person") if inside(p)]
            frames.append((cars, peds))
            el.clear()
    os.remove(path)
    return frames


def bridge_shapes():
    """Shapes of the crossings removed in the bridge net (present in today, absent in both)."""
    def shapes(f):
        s = open(f).read()
        return {m.group(1): [tuple(map(float, p.split(","))) for p in m.group(2).split()]
                for m in re.finditer(r'<edge id="(:[^"]+_c\d+)" function="crossing".*?shape="([^"]+)"', s, re.S)}
    today, both = shapes(f"{D}/{BRIDGE_REF or SCEN[0][1]}.net.xml"), shapes(f"{D}/{SCEN[1][1]}.net.xml")
    return [v for k, v in today.items() if k not in both]


def main():
    x0, y0, x1, y1 = BOX
    s = PANE / (x1 - x0)
    W, H = PANE, int((y1 - y0) * s)
    BLOCK = HEAD + H + (34 if STACK else 0)
    O = [(MARGIN, k * BLOCK) for k in range(len(SCEN))] if STACK else [(MARGIN, 0), (2 * MARGIN + W, 0)]
    P = lambda x, y, o: (o[0] + (x - x0) * s, o[1] + HEAD + (y1 - y) * s)  # noqa: E731
    size = (W + 2 * MARGIN, len(SCEN) * BLOCK + FOOT) if STACK else (2 * W + 3 * MARGIN, HEAD + H + FOOT)
    FY = size[1] - FOOT          # footer top
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 16); small = ImageFont.truetype("DejaVuSans.ttf", 13)
        tiny = ImageFont.truetype("DejaVuSans-Bold.ttf", 11)
    except OSError:
        font = small = tiny = ImageFont.load_default()
    mps = []                                      # one canvas per pane; only its rectangle is kept (clip)
    bridges = bridge_shapes()
    for k, (key, netname, _) in enumerate(SCEN):
        mp = Image.new("RGB", size, "white"); mps.append(mp)
        d = ImageDraw.Draw(mp)
        net = sumolib.net.readNet(f"{D}/{netname}.net.xml", withInternal=True)
        o = O[k]
        for e in net.getEdges():
            fn = e.getFunction()
            if fn in ("walkingarea", "internal"):
                continue
            for ln in e.getLanes():
                pts = [P(x, y, o) for x, y in ln.getShape()]
                if fn == "crossing":
                    d.line(pts, fill=(147, 197, 253), width=max(3, int(4 * s)))      # zebra at street level
                elif ln.allows("pedestrian") and not ln.allows("passenger"):
                    d.line(pts, fill=(241, 245, 249), width=max(1, int(2.5 * s)))    # sidewalk
                else:
                    d.line(pts, fill=(209, 213, 219), width=max(2, int(3.2 * s)))
        if k in BRIDGE_PANES:                                                     # bridges drawn on top
            if ALL:
                for name, (a, b) in ROUND1.items():
                    (ax, ay), (bx, by) = (net.convertLonLat2XY(*a), net.convertLonLat2XY(*b))
                    ux, uy = bx - ax, by - ay; L = (ux * ux + uy * uy) ** .5; ux, uy = ux / L, uy / L
                    mx, my = (ax + bx) / 2, (ay + by) / 2
                    pts = [P(mx - 15 * ux, my - 15 * uy, o), P(mx + 15 * ux, my + 15 * uy, o)]
                    d.line(pts, fill=(15, 118, 110), width=12); d.line(pts, fill=(45, 212, 191), width=6)
                    d.text((pts[1][0] + 6, pts[1][1] - 16), name, fill=(15, 118, 110), font=tiny)
            for sh in bridges:
                pts = [P(x, y, o) for x, y in sh]
                d.line(pts, fill=(15, 118, 110), width=12)
                d.line(pts, fill=(45, 212, 191), width=6)
    bg = Image.new("RGB", size, "white")
    for o, mp in zip(O, mps):
        box = (int(o[0]), int(o[1] + HEAD), int(o[0] + W), int(o[1] + HEAD + H))
        bg.paste(mp.crop(box), box[:2])
    d = ImageDraw.Draw(bg)
    for k, o in enumerate(O):
        d.rectangle([o[0], o[1] + HEAD, o[0] + W, o[1] + HEAD + H], outline=(229, 231, 235))
        d.text((o[0] + 4, o[1] + 8), SCEN[k][2], fill=(17, 24, 39), font=font)
        d.text((o[0] + 4, o[1] + 30), SUBTITLE or (("Peace Ave, Namnansuren St → Sukhbaatar Square" if ALL else
               "Sukhbaatar Square") + ", north up"), fill=(107, 114, 128), font=tiny)
    # labels for the corners
    labels = {"J13": (2984, 1357), "J16": (3248, 1407), "NW": (2917, 1946), "NE": (3132, 1967)}
    if ALL:
        net0 = sumolib.net.readNet(f"{D}/{SCEN[0][1]}.net.xml")
        labels.update({f"{k} light": net0.convertLonLat2XY(*v[0]) for k, v in ROUND1.items()})
    labels.update(MORE_LABELS)
    for name, (x, y) in labels.items():
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            continue
        for o in O:
            cx, cy = P(x, y, o); d.text((cx + 10, cy + 6), name, fill=(37, 99, 235), font=tiny)
    for o in O:
        if y0 < 1680 < y1:
            cx, cy = P(3060, 1680, o); d.text((cx - 40, cy), "Sukhbaatar\n  Square", fill=(156, 163, 175), font=small)

    runs = [fcd(key, net, round1_tls(net) if ALL and k == 1 else ()) for k, (key, net, _) in enumerate(SCEN)]
    gif = []
    n = min(len(r) for r in runs)
    for i in range(n):
        im = bg.copy(); d = ImageDraw.Draw(im)
        for k, o in enumerate(O):
            cars, peds = runs[k][i]
            for x, y in peds:
                cx, cy = P(x, y, o); d.ellipse([cx - 1.8, cy - 1.8, cx + 1.8, cy + 1.8], fill=(37, 99, 235))
            for x, y, v, bus in cars:
                c = (220, 38, 38) if v < 5 else (245, 158, 11) if v < 20 else (22, 163, 74)
                cx, cy = P(x, y, o); r = 3.6 if bus else 2.6
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c, outline=(17, 24, 39) if bus else None)
            stopped = 100 * sum(v < 5 for _, _, v, _ in cars) / len(cars) if cars else 0
            d.text((o[0] + 4, o[1] + HEAD + H + (8 if ALL else 8)),
                   f"{len(cars)} vehicles · {stopped:.0f}% stopped · {len(peds)} people on street",
                   fill=(17, 24, 39), font=small)
        t = i * EVERY
        d.text((MARGIN, FY + 32 if STACK else HEAD + H + 32),
               f"t = {t // 60:02d}:{t % 60:02d}   ·   {CAPTION}   ·   "
               "cars: green >20 km/h, yellow 5–20, red stopped",
               fill=(75, 85, 99), font=small)
        d.text((MARGIN, FY + 50 if STACK else HEAD + H + 50),
               "blue dots = people walking · light blue = zebra crossing · teal = footbridge (people on it leave the road)"
               "   ·   MOSS / Eclipse SUMO", fill=(75, 85, 99), font=small)
        gif.append(im.convert("P", palette=Image.ADAPTIVE, colors=48))
        if t in (300, 600, 1200, 1500):
            im.save(f"{D}/footbridges{SUFFIX}-{DEM}-{PEDS}-{t // 60:02d}min.png")
    out = f"{D}/footbridges{SUFFIX}-{DEM}-{PEDS}.gif"
    gif[0].save(out, save_all=True, append_images=gif[1:], duration=80, loop=0, optimize=True)
    print("Saved", out, f"{os.path.getsize(out) / 1e6:.1f} MB, {len(gif)} frames")


if __name__ == "__main__":
    main()
