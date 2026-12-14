#!/usr/bin/env python3
"""Build the low-poly 3D model data of Ulaanbaatar: every OSM building with its
height and details, every road, the hotspots, and a screening flag per building.

Inputs:  data/raw/ub.osm (roads), data/raw/ub-buildings.json (fetch_ub_buildings.py),
         02-research/hotspots.csv
Output:  03-solution-simulation/city-3d/buildings.json, roads.json, meta.json

Screening flags (a first filter for engineers, NOT a decision to demolish anything):
  1 widen-hotspot   building within the strip a main road would need for +1 lane each way
                    (plus 3 m sidewalk), on a main road within HOTSPOT_R of a hotspot
  2 widen-other     same strip test on main roads elsewhere
  3 generator-hot   school, kindergarten, hospital, market, mall... within HOTSPOT_R of a
                    hotspot: drop-off and parking traffic feeding the jam ("care section")
  4 generator       the same kinds of place elsewhere
  0 none
"""
import csv
import json
import math
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "03-solution-simulation" / "city-3d"
LON0, LAT0 = 106.9177, 47.9186  # Sukhbaatar Square
KX = math.cos(math.radians(LAT0)) * 111_320.0
KY = 110_574.0
HOTSPOT_R = 500.0       # m: buildings this close to a hotspot count as "at the hotspot"
LANE_W = 3.5            # m
EXTRA = LANE_W + 3.0    # m per side: one more lane + sidewalk
CELL = 100.0            # m grid for spatial lookups

MAIN = {"motorway", "trunk", "primary", "secondary", "motorway_link", "trunk_link",
        "primary_link", "secondary_link"}
ROAD_CLASS = {  # code, default total lanes
    "motorway": (0, 4), "trunk": (0, 4), "primary": (1, 4), "secondary": (2, 2),
    "tertiary": (3, 2), "motorway_link": (1, 1), "trunk_link": (1, 1), "primary_link": (1, 1),
    "secondary_link": (2, 1), "tertiary_link": (3, 1), "unclassified": (4, 2),
    "residential": (4, 2), "living_street": (4, 1), "service": (5, 1),
}
GEN_KIND = {"school": "School", "kindergarten": "Kindergarten", "college": "College",
            "university": "University", "hospital": "Hospital", "clinic": "Clinic",
            "marketplace": "Market", "parking": "Parking", "mall": "Mall",
            "supermarket": "Supermarket", "department_store": "Department store"}


def xy(lon, lat):
    return ((lon - LON0) * KX, (lat - LAT0) * KY)


def num(s):
    if not s:
        return None
    m = re.match(r"\s*([0-9]+(?:[.,][0-9]+)?)", s)
    return float(m.group(1).replace(",", ".")) if m else None


def seg_pt(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def seg_seg(a, b, c, d):
    def ccw(p, q, r):
        return (r[1] - p[1]) * (q[0] - p[0]) - (q[1] - p[1]) * (r[0] - p[0])
    if (ccw(a, c, d) > 0) != (ccw(b, c, d) > 0) and (ccw(a, b, c) > 0) != (ccw(a, b, d) > 0):
        return 0.0
    return min(seg_pt(*a, *c, *d), seg_pt(*b, *c, *d), seg_pt(*c, *a, *b), seg_pt(*d, *a, *b))


def inside(px, py, ring):
    r = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi:
            r = not r
        j = i
    return r


def area_centroid(ring):
    a = cx = cy = 0.0
    for i in range(len(ring) - 1):
        x0, y0 = ring[i]
        x1, y1 = ring[i + 1]
        f = x0 * y1 - x1 * y0
        a += f
        cx += (x0 + x1) * f
        cy += (y0 + y1) * f
    if abs(a) < 1e-9:
        xs, ys = zip(*ring)
        return 0.0, sum(xs) / len(xs), sum(ys) / len(ys)
    return abs(a) / 2, cx / (3 * a), cy / (3 * a)


def join_rings(parts):
    """Join outer member ways of a multipolygon into closed rings."""
    parts = [p[:] for p in parts if len(p) >= 2]
    rings = []
    while parts:
        cur = parts.pop(0)
        changed = True
        while cur[0] != cur[-1] and changed:
            changed = False
            for i, p in enumerate(parts):
                if p[0] == cur[-1]:
                    cur += p[1:]
                elif p[-1] == cur[-1]:
                    cur += p[::-1][1:]
                elif p[-1] == cur[0]:
                    cur = p[:-1] + cur
                elif p[0] == cur[0]:
                    cur = p[::-1][:-1] + cur
                else:
                    continue
                parts.pop(i)
                changed = True
                break
        if cur[0] == cur[-1] and len(cur) >= 4:
            rings.append(cur)
    return rings


def load_roads():
    nodes, roads = {}, []
    for _, el in ET.iterparse(ROOT / "data" / "raw" / "ub.osm"):
        if el.tag == "node":
            nodes[el.get("id")] = xy(float(el.get("lon")), float(el.get("lat")))
        elif el.tag == "way":
            tags = {t.get("k"): t.get("v") for t in el.findall("tag")}
            hw = tags.get("highway")
            if hw in ROAD_CLASS:
                pts = [nodes[n.get("ref")] for n in el.findall("nd") if n.get("ref") in nodes]
                if len(pts) >= 2:
                    code, dl = ROAD_CLASS[hw]
                    lanes = num(tags.get("lanes")) or dl
                    if tags.get("oneway") == "yes" and not tags.get("lanes"):
                        lanes = max(1, dl // 2)
                    roads.append({"pts": pts, "cls": code, "hw": hw, "lanes": lanes,
                                  "oneway": tags.get("oneway") == "yes",
                                  "name": tags.get("name:en") or tags.get("name") or "",
                                  "name_mn": tags.get("name") or ""})
            el.clear()
    return roads


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    print("roads ...", flush=True)
    roads = load_roads()
    grid = defaultdict(list)  # main-road segments
    for ri, r in enumerate(roads):
        if r["hw"] not in MAIN:
            continue
        for a, b in zip(r["pts"], r["pts"][1:]):
            x0, x1 = sorted((a[0], b[0]))
            y0, y1 = sorted((a[1], b[1]))
            for gx in range(int(x0 // CELL) - 1, int(x1 // CELL) + 2):
                for gy in range(int(y0 // CELL) - 1, int(y1 // CELL) + 2):
                    grid[(gx, gy)].append((a, b, ri))

    hotspots = []
    with open(ROOT / "02-research" / "hotspots.csv") as f:
        for row in csv.DictReader(f):
            if row["lat"] and row["lon"]:
                x, y = xy(float(row["lon"]), float(row["lat"]))
                hotspots.append({"id": row["id"], "name": row["name"], "name_mn": row["name_mn"],
                                 "type": row["type"], "x": round(x, 1), "y": round(y, 1),
                                 "evidence": row["evidence"]})

    print("buildings ...", flush=True)
    raw = json.load(open(ROOT / "data" / "raw" / "ub-buildings.json"))["elements"]
    blds, gen_pts, gen_areas = [], [], []
    for e in raw:
        tags = e.get("tags", {})
        kind = GEN_KIND.get(tags.get("amenity")) or GEN_KIND.get(tags.get("shop"))
        rings = []
        if e["type"] == "way" and "geometry" in e:
            ring = [xy(p["lon"], p["lat"]) for p in e["geometry"]]
            if len(ring) >= 4 and ring[0] == ring[-1]:
                rings = [ring]
        elif e["type"] == "relation":
            outers = [[xy(p["lon"], p["lat"]) for p in m["geometry"]]
                      for m in e.get("members", []) if m.get("role") == "outer" and "geometry" in m]
            rings = join_rings(outers)
        if "building" in tags:
            for ring in rings:
                blds.append({"ring": ring, "tags": tags, "osm": f"{e['type'][0]}{e['id']}", "gen": kind})
        elif kind:
            if e["type"] == "node":
                gen_pts.append((xy(e["lon"], e["lat"]), kind, tags.get("name", "")))
            else:
                for ring in rings:
                    gen_areas.append((ring, kind, tags.get("name", "")))

    bgrid = defaultdict(list)
    for i, b in enumerate(blds):
        a, cx, cy = area_centroid(b["ring"])
        b["area"], b["cx"], b["cy"] = a, cx, cy
        bgrid[(int(cx // CELL), int(cy // CELL))].append(i)
    for (px, py), kind, name in gen_pts:  # POI node inside a building
        for i in bgrid.get((int(px // CELL), int(py // CELL)), []) + [
                j for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy
                for j in bgrid.get((int(px // CELL) + dx, int(py // CELL) + dy), [])]:
            if inside(px, py, blds[i]["ring"]):
                blds[i]["gen"] = blds[i]["gen"] or kind
                blds[i]["gen_name"] = name
                break
    for ring, kind, name in gen_areas:  # buildings on a school / hospital / market site
        xs, ys = zip(*ring)
        for gx in range(int(min(xs) // CELL), int(max(xs) // CELL) + 1):
            for gy in range(int(min(ys) // CELL), int(max(ys) // CELL) + 1):
                for i in bgrid.get((gx, gy), []):
                    b = blds[i]
                    if not b["gen"] and inside(b["cx"], b["cy"], ring):
                        b["gen"], b["gen_name"] = kind, name

    print(f"{len(blds)} buildings, classifying ...", flush=True)
    types, names, counts = [], [], defaultdict(int)
    tidx, nidx = {}, {}

    def intern(val, lst, idx):
        if val not in idx:
            idx[val] = len(lst)
            lst.append(val)
        return idx[val]

    out = {"coords": [], "ring": [], "h": [], "lv": [], "est": [], "cat": [], "type": [],
           "name": [], "osm": [], "area": [], "road": [], "roadd": [], "need": [], "hot": [],
           "hotd": [], "addr": [], "gen": []}
    lx = ly = 0
    for b in blds:
        t, ring = b["tags"], b["ring"]
        btype = t.get("building", "yes")
        levels = num(t.get("building:levels"))
        h = num(t.get("height"))
        est = 0
        if h is None:
            if levels:
                h = levels * 3.0 + (1.0 if t.get("roof:shape") not in (None, "flat") else 0.0)
            else:
                est = 1
                if btype in ("ger", "yurt"):
                    levels = 1
                elif btype in ("apartments", "residential"):
                    levels = 5
                elif btype in ("commercial", "office", "retail", "hospital", "school", "university"):
                    levels = 3
                elif b["area"] > 600:
                    levels = 3
                elif b["area"] > 200:
                    levels = 2
                else:
                    levels = 1
                h = levels * 3.0
        # nearest main road and the widening test
        cx, cy = b["cx"], b["cy"]
        best, bestd, need = None, 1e9, 0.0
        cand = {}
        for gx in (int(cx // CELL) - 1, int(cx // CELL), int(cx // CELL) + 1):
            for gy in (int(cy // CELL) - 1, int(cy // CELL), int(cy // CELL) + 1):
                for s in grid.get((gx, gy), []):
                    cand[id(s)] = s
        conflict = False
        for a, bb, ri in cand.values():
            d = min(seg_seg(ring[k], ring[k + 1], a, bb) for k in range(len(ring) - 1))
            if inside(a[0], a[1], ring):
                d = 0.0
            r = roads[ri]
            per_side = r["lanes"] * LANE_W / (1 if r["oneway"] else 2)
            strip = per_side + EXTRA
            if d < bestd:
                best, bestd, need = ri, d, strip
            if d < strip:
                conflict = True
                if d < bestd + 1e-6:
                    best, bestd, need = ri, d, strip
        hi, hd = -1, 1e9
        for k, hs in enumerate(hotspots):
            dd = math.hypot(cx - hs["x"], cy - hs["y"])
            if dd < hd:
                hi, hd = k, dd
        near_hot = hd <= HOTSPOT_R
        if conflict:
            cat = 1 if near_hot else 2
        elif b["gen"]:
            cat = 3 if near_hot else 4
        else:
            cat = 0
        counts[cat] += 1

        ring_q = [(round(x * 10), round(y * 10)) for x, y in ring[:-1]]
        out["ring"].append(len(ring_q))
        for x, y in ring_q:
            out["coords"] += [x - lx, y - ly]
            lx, ly = x, y
        out["h"].append(round(h, 1))
        out["lv"].append(int(levels) if levels else 0)
        out["est"].append(est)
        out["cat"].append(cat)
        out["type"].append(intern(btype, types, tidx))
        nm = t.get("name:en") or t.get("name") or b.get("gen_name") or ""
        if t.get("name") and t.get("name:en") and t["name"] != t["name:en"]:
            nm = f"{t['name:en']} / {t['name']}"
        out["name"].append(intern(nm, names, nidx))
        out["osm"].append(b["osm"])
        out["area"].append(round(b["area"]))
        out["road"].append(best if best is not None else -1)
        out["roadd"].append(round(bestd, 1) if best is not None else -1)
        out["need"].append(round(need, 1) if best is not None else 0)
        out["hot"].append(hi)
        out["hotd"].append(round(hd))
        addr = " ".join(x for x in (t.get("addr:street", ""), t.get("addr:housenumber", "")) if x)
        out["addr"].append(intern(addr, names, nidx))
        out["gen"].append(intern(b["gen"] or "", types, tidx))

    out["types"], out["names"] = types, names
    out["n"] = len(blds)
    json.dump(out, open(OUT / "buildings.json", "w"), separators=(",", ":"), ensure_ascii=False)

    rq = {"coords": [], "len": [], "cls": [], "lanes": [], "oneway": [], "name": [], "hw": []}
    rnames, rnidx = [], {}
    for r in roads:
        lx = ly = 0
        pts = [(round(x), round(y)) for x, y in r["pts"]]
        rq["len"].append(len(pts))
        for x, y in pts:
            rq["coords"] += [x - lx, y - ly]
            lx, ly = x, y
        rq["cls"].append(r["cls"])
        rq["lanes"].append(r["lanes"])
        rq["oneway"].append(1 if r["oneway"] else 0)
        nm = r["name"] if r["name"] == r["name_mn"] or not r["name_mn"] else f"{r['name']} / {r['name_mn']}"
        rq["name"].append(intern(nm, rnames, rnidx))
        rq["hw"].append(r["hw"])
    rq["names"] = rnames
    json.dump(rq, open(OUT / "roads.json", "w"), separators=(",", ":"), ensure_ascii=False)

    meta = {"origin": [LON0, LAT0], "hotspots": hotspots, "counts": counts,
            "hotspot_r": HOTSPOT_R, "lane_w": LANE_W, "extra": EXTRA,
            "n_buildings": len(blds), "n_roads": len(roads),
            "downloaded": __import__("datetime").date.fromtimestamp((ROOT / "data" / "raw" / "ub-buildings.json").stat().st_mtime).isoformat(),
            "levels_tagged": sum(1 for b in blds if b["tags"].get("building:levels") or b["tags"].get("height"))}
    meta["expect_mb"] = round(((OUT / "buildings.json").stat().st_size + (OUT / "roads.json").stat().st_size) / 1e6, 1)
    json.dump(meta, open(OUT / "meta.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: meta[k] for k in ("n_buildings", "n_roads", "levels_tagged", "counts")}), flush=True)
    for f in ("buildings.json", "roads.json"):
        print(f, f"{(OUT / f).stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
