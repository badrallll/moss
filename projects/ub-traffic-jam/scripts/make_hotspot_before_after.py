#!/usr/bin/env python3
"""Now vs after-fix concept images for the four calibration junctions.

Draws on the close satellite images (02-research/hotspots/img/<ID>-close.jpg, 240 x 240 m,
1200 px, north up). Left panel: what the 2026-04-07 image shows (queues, bus stops at the stop
line). Right panel: the proposed fix drawn in (concept only: effects still to be tested in SUMO).

Run from the project folder:
  uv run --with pillow python3 scripts/make_hotspot_before_after.py
Output: 02-research/hotspots/img/<ID>-now-vs-after.jpg
"""
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

IMG = "02-research/hotspots/img"
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
RED, AMBER, GREEN, BLUE, WHITE = (230, 40, 40), (255, 170, 0), (40, 200, 90), (40, 140, 255), (255, 255, 255)

# Pixel coordinates on the 1200 px close image (0.2 m/px).
# queue: polygon + label; bus: rectangle + label; box: junction box polygon
J = {
    "J13": {
        "title": "J13 Central Post Office / Төв шуудан",
        "box": [(470, 505), (720, 505), (740, 700), (460, 700)],
        "queues": [
            ([(0, 545), (370, 545), (370, 640), (0, 640)], "EB queue ≥240 m"),
            ([(575, 0), (665, 0), (665, 460), (575, 460)], "SB queue ≈200 m"),
            ([(740, 500), (1200, 440), (1200, 545), (740, 560)], "WB queue → J16", (900, 570)),
        ],
        "now_bus": [((745, 445, 1090, 505), "7–8 buses at stop line")],
        "after_bus": [((120, 500, 330, 540), "Bus stop moved far side")],
        "after_notes": ["Bus stop moved past the junction (far side)",
                        "Yellow box (painted 2026?): enforce, keep clear",
                        "Run J13 + J16 on one signal plan"],
        "arrows": [((900, 475), (230, 520))],
    },
    "J16": {
        "title": "J16 Sukhbaatar Sq. SE corner / Сүхбаатарын талбай ЗУ булан",
        "box": [(470, 520), (700, 520), (720, 690), (470, 690)],
        "queues": [
            ([(0, 600), (470, 590), (470, 700), (0, 720)], "EB queue ≈250 m (back to J13)"),
            ([(710, 470), (1200, 430), (1200, 540), (710, 570)], "WB queue ≥280 m"),
            ([(370, 250), (440, 250), (560, 540), (470, 560)], "Univ. St queue ≈120 m"),
        ],
        "light": [([(640, 720), (800, 720), (800, 1200), (640, 1200)], "Olympic St: light (04-07)")],
        "now_bus": [],
        "after_bus": [],
        "after_notes": ["Yellow box (painted 2026?): enforce, keep clear",
                        "Check Olympic St green: light 04-07,",
                        "  but red on Google live 12-20",
                        "Run J13 + J16 on one signal plan"],
        "arrows": [],
    },
    "J05": {
        "title": "J05 West 4-way / Баруун 4 зам",
        "box": [(500, 500), (690, 500), (690, 690), (500, 690)],
        "queues": [
            ([(0, 600), (520, 590), (520, 720), (0, 740)], "EB queue ≈170 m"),
            ([(530, 700), (650, 700), (650, 1200), (530, 1200)], "NB queue ≈250 m"),
        ],
        "now_bus": [((560, 150, 660, 350), "Buses at stop")],
        "after_bus": [],
        "after_notes": ["Yellow box (painted 2026?): enforce, keep clear",
                        "Coordinate with the junction 250 m south",
                        "  so the NB queue does not block it",
                        "More green for EB + NB (busiest flows)"],
        "arrows": [],
    },
    "J01": {
        "title": "J01 East 4-way / Зүүн 4 зам",
        "box": [(480, 520), (690, 520), (700, 710), (480, 710)],
        "queues": [
            ([(700, 560), (1200, 570), (1200, 745), (700, 640)], "WB queue ≥280 m"),
        ],
        "now_bus": [((360, 565, 490, 635), "Buses at stop line"),
                    ((555, 320, 635, 500), "Buses at stop line")],
        "after_bus": [((770, 700, 930, 740), "EB stop moved far side"),
                      ((555, 760, 615, 900), "SB stop moved far side")],
        "after_notes": ["Both bus stops moved past the junction",
                        "Yellow box (painted 2026?): enforce, keep clear",
                        "More green for WB (heaviest flow, morning)"],
        "arrows": [],
    },
}


# Added 2026-12-20 from the satellite notes of the other hotspots (pixel boxes checked by eye).
J_EXTRA = {
 "J15": {"title": "J15 25th Pharmacy / 25-р эмийн сан", "load": "heavy",
   "box": [(470,570),(560,515),(700,495),(705,630),(690,710),(630,725),(470,715)],
   "queues": [([(0,605),(465,600),(470,715),(0,715)], "EB ≥130 m"),
              ([(705,495),(1000,488),(1000,565),(705,575)], "WB ≈60 m"),
              ([(680,725),(720,705),(905,985),(865,1010)], "SE diagonal ≈70 m", (760,1020))],
   "now_bus": [], "after_bus": [], "arrows": [],
   "after_notes": ["More green for EB + SE diagonal", "Tighten the skewed SE corner", "Yellow box (painted 2026?): check / enforce"]},
 "J17": {"title": "J17 Sukhbaatar Sq. NE corner / Сүхбаатарын талбай ЗХ булан", "load": "heavy",
   "box": [(495,500),(610,490),(700,495),(700,600),(650,700),(495,700)],
   "queues": [([(505,0),(600,0),(600,490),(505,490)], "SB ≥90 m"),
              ([(270,605),(495,600),(495,665),(270,670)], "W arm ≈45 m", (160,680)),
              ([(860,500),(1200,495),(1200,560),(860,565)], "WB ≥70 m (part parked)")],
   "now_bus": [((398,636,458,660), "Bus near stop line")], "after_bus": [], "arrows": [],
   "after_notes": ["Run J17 + J18 as one signal pair", "More green for SB University St", "No kerb parking on the east arm", "Yellow box (painted 2026?): check / enforce"]},
 "J18": {"title": "J18 Sukhbaatar Sq. NW corner / Сүхбаатарын талбай БХ булан", "load": "heavy",
   "box": [(510,505),(605,505),(700,540),(700,625),(600,645),(555,610),(555,520)],
   "queues": [([(510,260),(600,260),(600,505),(510,505)], "SB ≈50 m"),
              ([(300,515),(555,520),(555,610),(300,600)], "EB ≈55 m", (300,620)),
              ([(700,570),(1200,560),(1200,612),(700,617)], "Link full → J17", (760,625))],
   "now_bus": [], "after_bus": [], "arrows": [],
   "after_notes": ["Run J18 + J17 as one signal pair", "Keep the J18→J17 link clear", "Yellow box (painted 2026?): check / enforce"]},
 "J19": {"title": "J19 Sukhbaatar Sq. east side / Сүхбаатарын талбай зүүн тал", "load": "moderate",
   "box": [(520,515),(635,515),(690,520),(690,605),(680,650),(555,650),(530,600)],
   "queues": [([(685,520),(1000,520),(1000,562),(685,567)], "WB ≈60 m (part parked?)")],
   "now_bus": [], "after_bus": [], "arrows": [],
   "after_notes": ["Angle parking near the junction → parallel or removed"]},
}
J_EXTRA.update({
 "J04": {"title": "J04 Sapporo / Саппоро", "load": "heavy",
   "box": [(770,510),(1000,510),(1010,790),(770,790)],
   "queues": [([(825,20),(900,20),(900,490),(825,490)], "SB ≈100 m"),
              ([(895,800),(1000,800),(1000,1200),(895,1200)], "NB ≈145 m", (760,1150)),
              ([(1010,555),(1200,555),(1200,625),(1010,625)], "WB ≈195 m", (1010,635)),
              ([(0,700),(760,700),(760,800),(0,840)], "EB moderate", (20,850))],
   "now_bus": [((265,595,650,645), "4 buses at WB stop")], "after_bus": [((265,575,650,600), "WB bus bay (off the lane)")], "arrows": [],
   "after_notes": ["WB bus stop into a bay, off the traffic lane", "More green for SB + NB", "Yellow box (painted 2026?): check / enforce"]},
 "J06": {"title": "J06 Officers' Palace / Офицерын уулзвар (image 2025-03-18)", "load": "heavy",
   "box": [(860,490),(1200,470),(1200,820),(860,720)],
   "queues": [([(0,585),(540,590),(820,680),(800,735),(540,720),(0,660)], "EB ≥165 m"),
              ([(540,515),(1000,490),(1010,560),(540,590)], "WB exit packed", (560,450)),
              ([(1040,250),(1100,250),(1070,490),(1000,490)], "SB", (1040,200))],
   "now_bus": [((100,440,390,495), "WB buses")], "after_bus": [], "arrows": [],
   "after_notes": ["Roundabout: meter or signal the entries", "City multi-level design: compare in SUMO", "Roundabout is ≈98 m east of image centre"]},
 "J07": {"title": "J07 Monos / Моносын уулзвар", "load": "heavy (WB)",
   "box": [(520,520),(650,500),(660,740),(520,770)],
   "queues": [([(0,640),(560,585),(600,620),(560,660),(0,700)], "WB ≥260 m (exit side)", (20,720))],
   "now_bus": [], "after_bus": [], "arrows": [],
   "after_notes": ["Queue is on the exit side:", "  the bottleneck is further west", "Find the head of the queue first"]},
})

J_EXTRA.update({
 "J09": {"title": "J09 Peace Bridge / Энхтайвны гүүр", "load": "heavy",
   "box": [(545,525),(700,525),(700,665),(545,665)],
   "queues": [([(650,540),(1110,525),(1110,578),(650,590)], "WB ≈90 m to the T", (760,470)),
              ([(615,505),(655,505),(710,320),(675,315)], "SB", (700,250)),
              ([(1150,380),(1200,380),(1200,620),(1120,900),(1060,1200),(950,1200),(1030,900),(1100,600)], "Bridge packed ≈300 m", (870,1130))],
   "now_bus": [], "after_bus": [], "arrows": [],
   "after_notes": ["Retime signals at both bridge ends", "Bus priority over the bridge", "No kerb parking at the T"]},
 "J10": {"title": "J10 Narny Bridge / Нарны гүүр", "load": "heavy",
   "box": None,
   "queues": [([(545,330),(595,330),(572,650),(568,1200),(505,1200),(508,650)], "SB ≈275 m", (610,800))],
   "now_bus": [((518,985,568,1120), "Possible bus stop")], "after_bus": [], "arrows": [],
   "after_notes": ["Bottleneck is the junction 215 m south,", "  not the bridge: more SB green there", "No kerb parking on the approach"]},
 "J14": {"title": "J14 Wrestling Palace / Бөхийн өргөө", "load": "heavy",
   "box": [(490,515),(705,515),(705,650),(615,665),(495,690)],
   "queues": [([(705,488),(1175,488),(1175,582),(705,582)], "WB ≈260 m", (930,430)),
              ([(195,605),(475,605),(475,685),(195,685)], "EB ≈55 m", (195,720))],
   "now_bus": [((710,505,915,545), "WB stop at stop line"), ((290,650,465,688), "EB stop")],
   "after_bus": [((300,505,480,545), "WB stop far side"), ((720,650,900,688), "EB stop far side")], "arrows": [],
   "after_notes": ["Both bus stops moved past the junction", "No WB kerb parking", "Yellow box (painted 2026?): check / enforce"]},
})
J.update(J_EXTRA)
# capture date of the Esri image per hotspot (World_Imagery metadata)
DATES = {"J01": "2026-04-07", "J02": "2026-03-26", "J04": "2026-03-26", "J05": "2026-04-07", "J06": "2025-03-18", "J07": "2026-03-26", "J09": "2026-04-07", "J10": "2026-04-07", "J12": "2026-03-26", "J13": "2026-04-07", "J14": "2026-04-07", "J15": "2026-03-26", "J16": "2026-04-07", "J17": "2026-04-07", "J18": "2026-04-07", "J19": "2026-04-07"}


def font(n):
    return ImageFont.truetype(FONT, n)


def label(d, xy, text, fill, size=26):
    f = font(size)
    x, y = xy
    l, t, r, b = d.textbbox((x, y), text, font=f)
    d.rectangle((l - 6, t - 4, r + 6, b + 4), fill=(0, 0, 0, 190))
    d.text((x, y), text, font=f, fill=fill)


def hatch(d, poly, color, step=28, width=4):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    mask = Image.new("L", (1200, 1200), 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    lines = Image.new("RGBA", (1200, 1200), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lines)
    for k in range(-(y1 - y0), (x1 - x0) + (y1 - y0), step):
        ld.line([(x0 + k, y0), (x0 + k + (y1 - y0), y1)], fill=color + (255,), width=width)
        ld.line([(x0 + k, y1), (x0 + k + (y1 - y0), y0)], fill=color + (255,), width=width)
    clipped = Image.new("RGBA", (1200, 1200), (0, 0, 0, 0))
    clipped.paste(lines, (0, 0), mask)
    d._image.alpha_composite(clipped)
    d.polygon(poly, outline=color + (255,), width=6)


def panel(jid, cfg, after):
    base = Image.open(f"{IMG}/{jid}-close.jpg").convert("RGB")
    if after:
        base = ImageEnhance.Brightness(ImageEnhance.Color(base).enhance(0.4)).enhance(0.8)
    im = base.convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if not after:
        for q in cfg["queues"]:
            poly, text = q[0], q[1]
            d.polygon(poly, fill=RED + (90,), outline=RED + (255,), width=4)
            label(d, q[2] if len(q) > 2 else (poly[0][0] + 10, poly[0][1] + 8), text, WHITE)
        for poly, text in cfg.get("light", []):
            d.polygon(poly, fill=GREEN + (60,), outline=GREEN + (255,), width=4)
            label(d, (poly[0][0] + 10, poly[0][1] + 8), text, WHITE)
        for (x0, y0, x1, y1), text in cfg["now_bus"]:
            d.rectangle((x0, y0, x1, y1), outline=AMBER + (255,), width=6)
            label(d, (x0, y1 + 8), text, AMBER)
        if cfg.get("box"):
            d.polygon(cfg["box"], outline=WHITE + (200,), width=3)
    else:
        im.alpha_composite(ov)
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        if cfg.get("box") and any("ellow box" in n for n in cfg["after_notes"]):
            hatch(d, cfg["box"], (255, 220, 0))
        for (a, b) in cfg["arrows"]:
            d.line([a, b], fill=BLUE + (255,), width=6)
            d.ellipse((b[0] - 12, b[1] - 12, b[0] + 12, b[1] + 12), fill=BLUE + (255,))
        for (x0, y0, x1, y1), text in cfg["after_bus"]:
            d.rectangle((x0, y0, x1, y1), fill=BLUE + (120,), outline=BLUE + (255,), width=6)
            label(d, (x0, y1 + 8), text, (150, 200, 255))
        y = 1200 - 50 * len(cfg["after_notes"]) - 20
        for n in cfg["after_notes"]:
            label(d, (24, y), n, WHITE, 30)
            y += 50
    im.alpha_composite(ov)
    return im.convert("RGB")


def main():
    for jid, cfg in J.items():
        now, after = panel(jid, cfg, False), panel(jid, cfg, True)
        W, H, top, bot = 2440, 1200, 110, 70
        out = Image.new("RGB", (W, H + top + bot), (18, 18, 22))
        out.paste(now, (0, top))
        out.paste(after, (1240, top))
        d = ImageDraw.Draw(out)
        d.text((24, 18), cfg["title"], font=font(44), fill=WHITE)
        d.text((24, 72), f"NOW — satellite {DATES.get(jid, '?')} / Одоо", font=font(28), fill=(255, 140, 140))
        d.text((1264, 72), "AFTER FIX — concept, to test in SUMO / Засварын дараа (санаа)",
               font=font(28), fill=(140, 220, 255))
        d.text((24, H + top + 18),
               "240 × 240 m, north up. Red = queue, amber = buses stopped at the stop line, "
               "yellow hatch = box junction (reported painted in 2026, after this image), blue = moved bus stop.  Imagery © Esri, Vantor",
               font=font(24), fill=(180, 180, 180))
        path = f"{IMG}/{jid}-now-vs-after.jpg"
        out.save(path, quality=85, optimize=True)
        print(path)


if __name__ == "__main__":
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    main()
