#!/usr/bin/env python3
"""Render a side-by-side GIF (today vs a fix) of the Sukhbaatar Square simulation.

Run inside the SUMO Docker image from the project folder, after the two studies:
  python3 scripts/make_video.py [right=G2] [demand=medium] [minutes=30]
Output: 03-solution-simulation/output/square/video-<right>.gif + key-frame PNGs
"""
import os
import subprocess
import sys
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

sys.path.append(os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools"))
import sumolib  # noqa: E402

OUT = os.environ.get("STUDY_OUT", "03-solution-simulation/output/square")
RIGHT = sys.argv[1] if len(sys.argv) > 1 else "G2"
LEVEL = sys.argv[2] if len(sys.argv) > 2 else "medium"
END = 60 * int(sys.argv[3]) if len(sys.argv) > 3 else 1800
EVERY = 10          # simulated seconds per GIF frame
SCEN = {
    "S0": ("TODAY: fixed 90 s, cars block the box", "base", [], f"{LEVEL}.rou.xml"),
    "S3": ("S3: 60 s timing + yellow box", "boxed", [f"{LEVEL}-boxed.tls.add.xml", f"{LEVEL}-boxed.offsets.add.xml"], f"{LEVEL}.rou.xml"),
    "G2": ("G2: clockwise one-way loop + timing + box", "g2", [f"{LEVEL}-G2-geo.tls.add.xml", f"{LEVEL}-G2-geo.offsets.add.xml"], f"{LEVEL}-G2.geo.rou.xml"),
    "G4": ("G4: left bans + clockwise loop + timing + box", "g4", [f"{LEVEL}-G4-geo.tls.add.xml", f"{LEVEL}-G4-geo.offsets.add.xml"], f"{LEVEL}-G4.geo.rou.xml"),
}
PANE, MARGIN, HEAD, FOOT = 620, 14, 46, 70


def fcd(key):
    _, netname, adds, routes = SCEN[key]
    path = f"{OUT}/{LEVEL}-{key}.video.fcd.xml"
    cmd = ["sumo", "-n", f"{OUT}/{netname}.net.xml", "-r", f"{OUT}/{routes}", "--end", str(END),
           "--seed", "42", "--time-to-teleport", "300", "--no-step-log", "--no-warnings",
           "--fcd-output", path, "--device.fcd.period", str(EVERY)]
    if adds:
        cmd += ["-a", ",".join(f"{OUT}/{a}" for a in adds)]
    subprocess.run(cmd, check=True, capture_output=True)
    frames = []
    for _, el in ET.iterparse(path, events=("end",)):
        if el.tag == "timestep":
            frames.append([(float(v.get("x")), float(v.get("y")), float(v.get("speed")) * 3.6)
                           for v in el.findall("vehicle")])
            el.clear()
    os.remove(path)
    return frames


def main():
    net = sumolib.net.readNet(f"{OUT}/base.net.xml")
    x0, y0, x1, y1 = net.getBoundary()
    wide = (x1 - x0) > 1.4 * (y1 - y0)          # wide corridor -> panes stacked top/bottom
    s = (2 * PANE if wide else PANE) / max(x1 - x0, y1 - y0)
    W, H = int((x1 - x0) * s), int((y1 - y0) * s)
    BLOCK = HEAD + H + FOOT
    # pane origin (ox, oy) for left/top and right/bottom
    O = [(MARGIN, 0), (MARGIN, BLOCK)] if wide else [(MARGIN, 0), (2 * MARGIN + W, 0)]
    P = lambda x, y, o: (o[0] + (x - x0) * s, o[1] + HEAD + (y1 - y) * s)  # noqa: E731
    size = (W + 2 * MARGIN, 2 * BLOCK) if wide else (2 * W + 3 * MARGIN, BLOCK)
    bg = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(bg)
    for ox in O:
        for e in net.getEdges():
            d.line([P(x, y, ox) for x, y in e.getShape()], fill=(209, 213, 219),
                   width=max(2, int(len(e.getLanes()) * 3.2 * s)))
        for n in net.getNodes():
            if n.getType() == "traffic_light":
                cx, cy = P(*n.getCoord(), ox); d.rectangle([cx - 3, cy - 3, cx + 3, cy + 3], fill=(17, 24, 39))
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 17); small = ImageFont.truetype("DejaVuSans.ttf", 15)
        tiny = ImageFont.truetype("DejaVuSans-Bold.ttf", 12)
    except OSError:
        font = small = tiny = ImageFont.load_default()
    # label known hotspots that fall inside the study area
    import csv
    for r in csv.DictReader(open("02-research/hotspots.csv", encoding="utf-8")):
        if not r["lat"]:
            continue
        x, y = net.convertLonLat2XY(float(r["lon"]), float(r["lat"]))
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            continue
        for o in O:
            cx, cy = P(x, y, o)
            d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=(37, 99, 235), width=2)
            d.text((cx + 8, cy - 18), r["name_mn"].split(" (")[0][:22], fill=(37, 99, 235), font=tiny)
    left, right = fcd("S0"), fcd(RIGHT)
    gif, timeline = [], []
    for i in range(min(len(left), len(right))):
        im = bg.copy(); d = ImageDraw.Draw(im)
        for k, (key, fr, ox) in enumerate((("S0", left[i], O[0]), (RIGHT, right[i], O[1]))):
            stopped = sum(v < 5 for _, _, v in fr); avg = sum(v for *_, v in fr) / len(fr) if fr else 0
            for x, y, v in fr:
                c = (220, 38, 38) if v < 5 else (245, 158, 11) if v < 20 else (22, 163, 74)
                cx, cy = P(x, y, ox); d.ellipse([cx - 2.6, cy - 2.6, cx + 2.6, cy + 2.6], fill=c)
            d.text((ox[0], ox[1] + 14), SCEN[key][0], fill=(17, 24, 39), font=font)
            pct = 100 * stopped / len(fr) if fr else 0
            d.text((ox[0], ox[1] + HEAD + H + 12), f"{len(fr)} cars in area   {pct:.0f}% stopped   avg {avg:.0f} km/h",
                   fill=(17, 24, 39), font=font)
            if i * EVERY % 300 == 0:
                timeline.append((i * EVERY // 60, key, len(fr), round(pct), round(avg)))
        t = i * EVERY
        d.text((MARGIN, O[1][1] + HEAD + H + 40), f"t = {t // 60:02d}:{t % 60:02d}   ·   {LEVEL} demand, same synthetic trips   "
               "·   green >20 km/h  yellow 5–20  red stopped   ·   MOSS / Eclipse SUMO", fill=(75, 85, 99), font=small)
        gif.append(im.convert("P", palette=Image.ADAPTIVE, colors=32))
        if t in (300, 600, 1200, END - EVERY):
            im.save(f"{OUT}/frame-{RIGHT}-{t // 60:02d}min.png")
    out = f"{OUT}/video-{RIGHT}.gif"
    gif[0].save(out, save_all=True, append_images=gif[1:], duration=100, loop=0, optimize=True)
    print("Saved", out, f"{os.path.getsize(out) / 1e6:.1f} MB, {len(gif)} frames")
    print("minute  scenario  cars  stopped%  avg_kmh")
    for row in timeline:
        print("  %4d  %-8s %5d  %7d%%  %7d" % row)


if __name__ == "__main__":
    main()
