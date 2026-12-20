#!/usr/bin/env python3
"""HD explainer video (1920x1080 MP4): Peace Ave corridor today vs the clockwise one-way loop
round Sukhbaatar Square (scenario G2), from the corridor study (peace-ave-corridor.md).

Parts: title card -> whole corridor, 30 simulated minutes, both scenarios stacked, with live
stats and a chart -> zoom on Sukhbaatar Square side by side (cars + live traffic lights) -> end
card with results. Text in Mongolian with English lines.

Run inside the SUMO Docker image from the project folder, after the corridor study
(output/corridor/ must exist). Needs ffmpeg: either on PATH or the imageio-ffmpeg package:
  pip install --target /tmp/pylib imageio-ffmpeg
  PYTHONPATH=/tmp/pylib python3 scripts/make_video_hd.py
Output: 03-solution-simulation/output/video/peace-ave-today-vs-loop.mp4 (+ poster PNG)
Simulation data is cached in output/video/sim-*.npz; delete it to re-simulate.
"""
import math
import os
import shutil
import subprocess
import sys
import json
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.append(os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools"))
import sumolib  # noqa: E402
import traci  # noqa: E402

SRC = "03-solution-simulation/output/corridor"
OUT = "03-solution-simulation/output/video"
LEVEL = "medium"
END = 1800                      # simulated seconds shown (30 min)
FPS = 30
W, H = 1920, 1080
SCEN = {
    "S0": dict(mn="ӨНӨӨДӨР", en="Today: fixed 90 s signals, cars block junctions",
               net="base", routes=f"{LEVEL}.rou.xml", adds=[]),
    "G2": dict(mn="САНАЛ: талбайг тойрох нэг чиглэлийн хөдөлгөөн",
               en="Proposal: clockwise one-way loop round the square + signal timing + clear junctions",
               net="g2", routes=f"{LEVEL}-G2.geo.rou.xml",
               adds=[f"{LEVEL}-G2-geo.tls.add.xml", f"{LEVEL}-G2-geo.offsets.add.xml"]),
}
# views (lon_min, lat_min, lon_max, lat_max)
CORRIDOR = (106.8935, 47.9112, 106.9450, 47.9228)
SQUARE = (106.9128, 47.9150, 106.9222, 47.9207)
ZOOM_FROM, ZOOM_TO, ZOOM_SPEED = 480, 780, 10   # zoom part: minutes 8-13 at 10x real time

BG, ROAD, ROAD_EDGE, BLD, TXT, DIM = (11, 17, 32), (71, 85, 105), (51, 65, 85), (30, 41, 59), (241, 245, 249), (148, 163, 184)
ACC = (56, 189, 248)
SIG = {"r": (239, 68, 68), "R": (239, 68, 68), "y": (250, 204, 21), "Y": (250, 204, 21),
       "g": (34, 197, 94), "G": (34, 197, 94), "u": (250, 204, 21), "s": (239, 68, 68), "o": (148, 163, 184), "O": (148, 163, 184)}
CAVEAT_MN = "Загварчлал: машины тоо тооцоолсон (бодит тоолол биш), загвар хараахан тохируулагдаагүй."
CAVEAT_EN = "Simulation with estimated traffic, not yet calibrated to field data. Compare options, not a forecast."
LINK = "github.com/badrallll/moss  ·  MOSS · Eclipse SUMO"


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for d in ("/usr/share/fonts/truetype/dejavu/", ""):
        try:
            return ImageFont.truetype(d + name, size)
        except OSError:
            pass
    return ImageFont.load_default()


F = {k: font(s, b) for k, (s, b) in {"h1": (64, True), "h2": (40, True), "h3": (28, True), "b": (24, True),
                                      "t": (22, False), "s": (18, False), "xs": (15, False), "clock": (54, True)}.items()}


def speed_color(kmh):
    stops = [(0, (220, 38, 38)), (8, (249, 115, 22)), (20, (250, 204, 21)), (35, (74, 222, 128))]
    if kmh <= 0:
        return stops[0][1]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if kmh <= b:
            f = (kmh - a) / (b - a)
            return tuple(int(ca[i] + f * (cb[i] - ca[i])) for i in range(3))
    return stops[-1][1]


# ---------------------------------------------------------------- simulation
def simulate(key):
    cache = f"{OUT}/sim-{key}.npz"
    if os.path.exists(cache):
        z = np.load(cache, allow_pickle=True)
        return z["frames"].tolist(), z["tls"].tolist(), z["arrived"].tolist()
    c = SCEN[key]
    cmd = ["sumo", "-n", f"{SRC}/{c['net']}.net.xml", "-r", f"{SRC}/{c['routes']}", "--end", str(END),
           "--seed", "42", "--time-to-teleport", "300", "--no-step-log", "--no-warnings"]
    if c["adds"]:
        cmd += ["-a", ",".join(f"{SRC}/{a}" for a in c["adds"])]
    traci.start(cmd)
    V = traci.constants
    frames, tls, arrived, done = [], [], [], 0
    tl_ids = traci.trafficlight.getIDList()
    for step in range(END):
        traci.simulationStep()
        for vid in traci.simulation.getDepartedIDList():
            traci.vehicle.subscribe(vid, [V.VAR_POSITION, V.VAR_ANGLE, V.VAR_SPEED])
        done += traci.simulation.getArrivedNumber()
        res = traci.vehicle.getAllSubscriptionResults()
        fr = {}
        for vid, r in res.items():
            x, y = r[V.VAR_POSITION]
            fr[vid] = (x, y, r[V.VAR_ANGLE], r[V.VAR_SPEED] * 3.6)
        frames.append(fr)
        tls.append({t: traci.trafficlight.getRedYellowGreenState(t) for t in tl_ids})
        arrived.append(done)
    traci.close()
    np.savez_compressed(cache, frames=np.array(frames, dtype=object), tls=np.array(tls, dtype=object),
                        arrived=np.array(arrived))
    return frames, tls, arrived


def signal_heads(netfile):
    """tls id -> list of (link index, x, y) at the stop line of each controlled lane."""
    net = sumolib.net.readNet(netfile)
    heads = {}
    for tl in net.getTrafficLights():
        seen = {}
        for inc, _out, idx in tl.getConnections():
            shape = inc.getShape()
            (xa, ya), (xb, yb) = shape[-2], shape[-1]
            L = math.hypot(xb - xa, yb - ya) or 1
            # 1.5 m back from the lane end
            x, y = xb - (xb - xa) / L * 1.5, yb - (yb - ya) / L * 1.5
            seen.setdefault(inc.getID(), []).append((idx, x, y))
        heads[tl.getID()] = [v[0] for v in seen.values()] + [w for v in seen.values() for w in v[1:]]
    return net, heads


# ---------------------------------------------------------------- drawing
class View:
    def __init__(self, net, box, ox, oy, w, h):
        x0, y0 = net.convertLonLat2XY(box[0], box[1])
        x1, y1 = net.convertLonLat2XY(box[2], box[3])
        self.s = min(w / (x1 - x0), h / (y1 - y0))
        self.x0, self.y1 = x0, y1
        self.ox = ox + (w - (x1 - x0) * self.s) / 2
        self.oy = oy + (h - (y1 - y0) * self.s) / 2
        self.box = (ox, oy, ox + w, oy + h)
        self.net = net

    def p(self, x, y):
        return self.ox + (x - self.x0) * self.s, self.oy + (self.y1 - y) * self.s

    def inside(self, px, py, m=4):
        return self.box[0] - m <= px <= self.box[2] + m and self.box[1] - m <= py <= self.box[3] + m


def draw_base(img, v, buildings, labels, lane_w=3.2):
    d = ImageDraw.Draw(img)
    for poly in buildings:
        pts = [v.p(*v.net.convertLonLat2XY(lon, lat)) for lat, lon in poly]
        if any(v.inside(*q, 50) for q in pts):
            d.polygon(pts, fill=BLD)
    for e in v.net.getEdges():
        pts = [v.p(x, y) for x, y in e.getShape()]
        wpx = max(2, int(e.getLaneNumber() * lane_w * v.s))
        d.line(pts, fill=ROAD_EDGE, width=wpx + 2, joint="curve")
    for e in v.net.getEdges():
        pts = [v.p(x, y) for x, y in e.getShape()]
        d.line(pts, fill=ROAD, width=max(1, int(e.getLaneNumber() * lane_w * v.s)), joint="curve")
    for n in v.net.getNodes():
        shp = n.getShape()
        if len(shp) >= 3:
            d.polygon([v.p(x, y) for x, y in shp], fill=ROAD)
    for text, lon, lat, size in labels:
        px, py = v.p(*v.net.convertLonLat2XY(lon, lat))
        if v.inside(px, py, -10):
            f = F[size]
            tw = d.textlength(text, font=f)
            d.text((px - tw / 2, py), text, fill=DIM, font=f, stroke_width=3, stroke_fill=BG)


def draw_cars(d, v, fr, prev=None, f=1.0, rect=False):
    for vid, (x, y, ang, kmh) in valid(fr).items():
        if prev is not None and vid in prev and f < 1:
            px_, py_, pa, _ = prev[vid]
            x, y = px_ + (x - px_) * f, py_ + (y - py_) * f
        cx, cy = v.p(x, y)
        if not v.inside(cx, cy):
            continue
        c = speed_color(kmh)
        if rect:
            a = math.radians(ang)   # SUMO angle: 0 = north, clockwise
            dx, dy = math.sin(a), -math.cos(a)
            L, Wd = 4.6 * v.s / 2, 1.9 * v.s / 2
            nx, ny = -dy, dx
            pts = [(cx + dx * L + nx * Wd, cy + dy * L + ny * Wd), (cx + dx * L - nx * Wd, cy + dy * L - ny * Wd),
                   (cx - dx * L - nx * Wd, cy - dy * L - ny * Wd), (cx - dx * L + nx * Wd, cy - dy * L + ny * Wd)]
            d.polygon(pts, fill=c)
        else:
            r = 2.4
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)


def draw_signals(d, v, heads, state, r=2.2):
    for tl, hs in heads.items():
        st = state.get(tl)
        if not st:
            continue
        for idx, x, y in hs:
            if idx < len(st):
                cx, cy = v.p(x, y)
                if v.inside(cx, cy):
                    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SIG.get(st[idx], DIM))


def valid(fr):
    """drop vehicles SUMO reports with placeholder values (teleporting / not on a lane)"""
    return {k: v for k, v in fr.items() if v[3] >= 0 and abs(v[0]) < 1e6 and abs(v[1]) < 1e6}


def stats(fr):
    fr = valid(fr)
    n = len(fr)
    if not n:
        return 0, 0.0, 0.0
    sp = [s for *_, s in fr.values()]
    return n, 100 * sum(s < 5 for s in sp) / n, sum(sp) / n


def footer(d):
    d.rectangle([0, H - 44, W, H], fill=(2, 6, 23))
    d.text((30, H - 35), CAVEAT_MN, fill=DIM, font=F["s"])
    tw = d.textlength(LINK, font=F["s"])
    d.text((W - 30 - tw, H - 35), LINK, fill=DIM, font=F["s"])


def legend(d, x, y):
    d.text((x, y), "Хурд / speed", fill=TXT, font=F["b"])
    for i, (lab, k) in enumerate([("зогссон / stopped", 0), ("8 км/ц", 8), ("20 км/ц", 20), ("35+ км/ц", 40)]):
        yy = y + 38 + i * 30
        d.ellipse([x, yy, x + 18, yy + 18], fill=speed_color(k))
        d.text((x + 30, yy - 3), lab, fill=DIM, font=F["s"])
    yy = y + 38 + 4 * 30 + 10
    d.text((x, yy), "Гэрлэн дохио / signals", fill=TXT, font=F["b"])
    for i, (lab, c) in enumerate([("улаан", SIG["r"]), ("шар", SIG["y"]), ("ногоон", SIG["g"])]):
        d.ellipse([x + i * 120, yy + 40, x + i * 120 + 14, yy + 54], fill=c)
        d.text((x + i * 120 + 22, yy + 36), lab, fill=DIM, font=F["s"])


def chart(d, x, y, w, h, series, t, title):
    d.text((x, y - 34), title, fill=TXT, font=F["b"])
    d.rectangle([x, y, x + w, y + h], outline=ROAD_EDGE)
    for pct in (25, 50, 75, 100):
        yy = y + h - h * pct / 100
        d.line([x, yy, x + w, yy], fill=(30, 41, 59))
        d.text((x - 46, yy - 10), f"{pct}%", fill=DIM, font=F["xs"])
    for m in range(0, 31, 10):
        xx = x + w * m * 60 / END
        d.text((xx - 8, y + h + 6), f"{m}′", fill=DIM, font=F["xs"])
    for vals, col in series:
        pts = [(x + w * i / END, y + h - h * vals[i] / 100) for i in range(0, t + 1, 5)]
        if len(pts) > 1:
            d.line(pts, fill=col, width=3)


# ---------------------------------------------------------------- video
class Writer:
    def __init__(self, path):
        exe = shutil.which("ffmpeg")
        if not exe:
            import imageio_ffmpeg
            exe = imageio_ffmpeg.get_ffmpeg_exe()
        self.p = subprocess.Popen([exe, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                   "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                                   "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", path],
                                  stdin=subprocess.PIPE)
        self.n = 0

    def add(self, img, times=1):
        b = img.tobytes()
        for _ in range(times):
            self.p.stdin.write(b)
            self.n += 1

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def fade(w, a, b, frames=12):
    for i in range(1, frames + 1):
        w.add(Image.blend(a, b, i / frames))


def card(lines, sub=None):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    y = 300 if sub is None else 260
    for text, f, col in lines:
        tw = d.textlength(text, font=F[f])
        d.text(((W - tw) / 2, y), text, fill=col, font=F[f])
        y += F[f].size + 26
    if sub:
        sub(d, y)
    footer(d)
    return img


def load_buildings(box):
    path = "data/raw/ub-buildings.json"
    if not os.path.exists(path):
        return []
    out = []
    for e in json.load(open(path))["elements"]:
        g = e.get("geometry")
        if e["type"] == "way" and g and "building" in e.get("tags", {}):
            pts = [(p["lat"], p["lon"]) for p in g]
            if any(box[0] <= lon <= box[2] and box[1] <= lat <= box[3] for lat, lon in pts):
                out.append(pts)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    print("simulating (cached after first run)...")
    sim = {k: simulate(k) for k in SCEN}
    nets = {k: signal_heads(f"{SRC}/{SCEN[k]['net']}.net.xml") for k in SCEN}
    big = (min(CORRIDOR[0], SQUARE[0]), min(CORRIDOR[1], SQUARE[1]), max(CORRIDOR[2], SQUARE[2]), max(CORRIDOR[3], SQUARE[3]))
    blds = load_buildings(big)
    labels = [("Энх тайваны өргөн чөлөө", 106.9050, 47.9154, "t"), ("Баруун 4 зам", 106.8975, 47.9160, "s"),
              ("Зүүн 4 зам", 106.9411, 47.9195, "s"), ("Сүхбаатарын талбай", 106.9177, 47.9195, "s"),
              ("Төв шуудан", 106.9158, 47.9160, "xs"), ("Бөхийн өргөө", 106.9300, 47.9175, "xs")]
    print(f"{len(blds)} buildings; rendering...")
    w = Writer(f"{OUT}/peace-ave-today-vs-loop.mp4")

    # 1. title
    def title_sub(d, y):
        for text, f, col in [(CAVEAT_MN, "t", DIM), (CAVEAT_EN, "s", DIM)]:
            tw = d.textlength(text, font=F[f]); d.text(((W - tw) / 2, y + 30), text, fill=col, font=F[f]); y += 40
    title = card([("Энх тайваны өргөн чөлөөний түгжрэл", "h1", TXT),
                  ("Peace Avenue, Ulaanbaatar: traffic simulation", "h3", ACC),
                  ("Баруун 4 замаас Зүүн 4 зам хүртэл · 3.9 км · 30 минут", "t", DIM),
                  ("Өнөөдөр  vs  Сүхбаатарын талбайг тойрох нэг чиглэлийн хөдөлгөөн", "b", TXT)], title_sub)
    w.add(title, FPS * 5)

    # 2. corridor overview, stacked
    MAPW, PANEH, TOP = 1440, 446, 64
    panes, pimg = {}, {}
    base = Image.new("RGB", (W, H), BG)
    for i, k in enumerate(SCEN):
        oy = TOP + i * (PANEH + 40) + 34
        v = View(nets[k][0], CORRIDOR, 0, 0, MAPW, PANEH)
        pimg[k] = Image.new("RGB", (MAPW, PANEH), BG)
        draw_base(pimg[k], v, blds, labels)
        panes[k] = (v, oy)
    d0 = ImageDraw.Draw(base)
    for i, k in enumerate(SCEN):
        v, oy = panes[k]
        col = (248, 113, 113) if k == "S0" else (74, 222, 128)
        d0.rectangle([24, oy - 34, 34, oy - 8], fill=col)
        d0.text((44, oy - 36), SCEN[k]["mn"], fill=TXT, font=F["b"])
        d0.text((44 + d0.textlength(SCEN[k]["mn"], font=F["b"]) + 16, oy - 31), SCEN[k]["en"], fill=DIM, font=F["xs"])
    d0.text((24, 14), "Энх тайваны өргөн чөлөө, Баруун 4 зам → Зүүн 4 зам  ·  Peace Ave corridor, 3.9 km", fill=TXT, font=F["h3"])
    legend(d0, 1500, 640)
    footer(d0)
    stopped = {k: [stats(fr)[1] for fr in sim[k][0]] for k in SCEN}
    first = None
    for t in range(END):
        img = base.copy(); d = ImageDraw.Draw(img)
        for k in SCEN:
            v, oy = panes[k]
            pane = pimg[k].copy(); dp = ImageDraw.Draw(pane)
            draw_signals(dp, v, nets[k][1], sim[k][1][t], r=1.8)
            draw_cars(dp, v, sim[k][0][t])
            img.paste(pane, (24, oy))
        # side panel
        x = 1500
        d.text((x, 70), "Хугацаа / time", fill=DIM, font=F["s"])
        d.text((x, 92), f"{t // 60:02d}:{t % 60:02d}", fill=TXT, font=F["clock"])
        for j, k in enumerate(SCEN):
            n, pct, avg = stats(sim[k][0][t])
            col = (248, 113, 113) if k == "S0" else (74, 222, 128)
            yy = 175 + j * 110
            d.rectangle([x, yy, x + 8, yy + 92], fill=col)
            d.text((x + 20, yy), "Өнөөдөр / today" if k == "S0" else "Санал / loop", fill=TXT, font=F["b"])
            d.text((x + 20, yy + 34), f"{n:>5} машин   {pct:3.0f}% зогссон", fill=TXT, font=F["t"])
            d.text((x + 20, yy + 62), f"дундаж {avg:4.1f} км/ц   хүрсэн {sim[k][2][t]}", fill=DIM, font=F["s"])
        chart(d, x + 46, 440, 350, 150, [(stopped["S0"], (248, 113, 113)), (stopped["G2"], (74, 222, 128))], t,
              "Зогссон % / stopped")
        if first is None:
            first = img
            fade(w, title, img)
        w.add(img)
        if t == 1200:
            img.save(f"{OUT}/poster-corridor-20min.png")
    last_corr = img

    # 3. zoom on Sukhbaatar Square, side by side
    def zoom_sub(d, y):
        t = "Хоёр хувилбарыг зэрэгцүүлэн, хурдыг 10 дахин удаашруулав · side by side, 10x real time"
        tw = d.textlength(t, font=F["t"]); d.text(((W - tw) / 2, y + 20), t, fill=DIM, font=F["t"])
    zc = card([("Ойроос: Сүхбаатарын талбай", "h2", TXT), ("Zoom: Sukhbaatar Square",  "h3", ACC),
               (f"{ZOOM_FROM // 60}–{ZOOM_TO // 60} дахь минут", "t", DIM)], zoom_sub)
    fade(w, last_corr, zc)
    w.add(zc, FPS * 3)
    zbase = Image.new("RGB", (W, H), BG)
    zp, zimg = {}, {}
    PW, PH = 930, H - 130 - 56
    for i, k in enumerate(SCEN):
        v = View(nets[k][0], SQUARE, 0, 0, PW, PH)
        zimg[k] = Image.new("RGB", (PW, PH), BG)
        draw_base(zimg[k], v, blds, labels, lane_w=3.2)
        zp[k] = v
    dz = ImageDraw.Draw(zbase)
    for i, k in enumerate(SCEN):
        x = 20 + i * (PW + 20)
        col = (248, 113, 113) if k == "S0" else (74, 222, 128)
        dz.rectangle([x, 20, x + 10, 54], fill=col)
        dz.text((x + 22, 16), "ӨНӨӨДӨР" if k == "S0" else "САНАЛ: нэг чиглэлийн тойрог", fill=TXT, font=F["h3"])
        dz.text((x + 22, 54), SCEN[k]["en"][:90], fill=DIM, font=F["xs"])
    footer(dz)
    per = ZOOM_SPEED / FPS          # simulated seconds per video frame
    tt = float(ZOOM_FROM)
    firstz = None
    while tt < ZOOM_TO:
        i0 = int(tt); f = tt - i0
        img = zbase.copy(); d = ImageDraw.Draw(img)
        for i, k in enumerate(SCEN):
            v = zp[k]
            pane = zimg[k].copy(); dp = ImageDraw.Draw(pane)
            draw_signals(dp, v, nets[k][1], sim[k][1][i0], r=3.2)
            draw_cars(dp, v, sim[k][0][i0 + 1], prev=sim[k][0][i0], f=f, rect=True)
            img.paste(pane, (20 + i * (PW + 20), 130))
            n, pct, avg = stats(sim[k][0][i0])
            x = 20 + i * (PW + 20)
            d.rectangle([x, 84, x + 600, 120], fill=BG)
            d.text((x + 22, 86), f"{pct:3.0f}% зогссон  ·  дундаж {avg:4.1f} км/ц  ·  {i0 // 60:02d}:{i0 % 60:02d}",
                   fill=TXT, font=F["t"])
        if firstz is None:
            firstz = img
            fade(w, zc, img)
        w.add(img)
        if abs(tt - 660) < per / 2:
            img.save(f"{OUT}/poster-square-11min.png")
        tt += per
    last_z = img

    # 4. results card
    def res_sub(d, y):
        rows = [("", "Өнөөдөр / today", "Санал / loop"),
                ("Дундаж саатал / avg delay", "794 с", "654 с  (−18%)"),
                ("Зорчилт дууссан / trips done (90 мин)", "27%", "52%"),
                ("20 дахь минутад зогссон / stopped at min 20", "90%", "84%")]
        x0s = [380, 1060, 1380]
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                f = F["b"] if r == 0 or c == 0 else F["t"]
                col = TXT if r else DIM
                if r and c == 2:
                    col = (74, 222, 128)
                d.text((x0s[c], y + r * 52), cell, fill=col, font=f)
        y += len(rows) * 52 + 40
        for text, f, col in [("Дүгнэлт: уулзварыг чөлөөтэй байлгах ба нэг чиглэлийн тойрог тус болно,", "t", TXT),
                             ("гэхдээ эрэлт хэт өндөр тул түгжрэлийг бүрэн арилгахгүй.", "t", TXT),
                             ("Junction fixes help; demand measures are still needed.", "s", DIM),
                             ("", "s", DIM), (CAVEAT_MN, "s", DIM), (CAVEAT_EN, "s", DIM),
                             ("Өгөгдөл, код, арга зүй нээлттэй: github.com/badrallll/moss", "b", ACC)]:
            tw = d.textlength(text, font=F[f]); d.text(((W - tw) / 2, y), text, fill=col, font=F[f]); y += F[f].size + 14
    rc = card([("Үр дүн / Results", "h2", TXT)], res_sub)
    fade(w, last_z, rc)
    w.add(rc, FPS * 8)
    w.close()
    out = f"{OUT}/peace-ave-today-vs-loop.mp4"
    print(f"Saved {out}: {w.n} frames, {w.n / FPS:.0f} s, {os.path.getsize(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
