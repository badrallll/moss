#!/usr/bin/env python3
"""Extract every building in Ulaanbaatar, plus traffic-generating places
(schools, kindergartens, hospitals, markets, malls, parking), from OpenStreetMap.

Source: Geofabrik's daily Mongolia extract (the public Overpass servers refuse this
machine). Needs pyosmium, so run it with uv:

    uv run --with osmium scripts/fetch_ub_buildings.py

Output: Overpass-style JSON with geometry (data/raw/ub-buildings.json).
Data is (c) OpenStreetMap contributors, ODbL.
"""
import json
import sys
import urllib.request
from pathlib import Path

import osmium

ROOT = Path(__file__).resolve().parent.parent
PBF_URL = "https://download.geofabrik.de/asia/mongolia-latest.osm.pbf"
PBF = ROOT / "data" / "raw" / "mongolia-latest.osm.pbf"
OUT = ROOT / "data" / "raw" / "ub-buildings.json"
S, W, N, E = 47.83, 106.70, 48.02, 107.15  # same box as fetch_ub_osm.py
AMENITY = {"school", "kindergarten", "college", "university", "hospital", "clinic", "marketplace", "parking"}
SHOP = {"mall", "supermarket", "department_store"}


def wanted(tags):
    return "building" in tags or tags.get("amenity") in AMENITY or tags.get("shop") in SHOP


def inbox(lat, lon):
    return S <= lat <= N and W <= lon <= E


def main():
    if not PBF.exists() or "--refresh" in sys.argv:
        print(f"Downloading {PBF_URL} ...", flush=True)
        urllib.request.urlretrieve(PBF_URL, PBF)
    els = []
    fp = osmium.FileProcessor(str(PBF)).with_areas().with_filter(osmium.filter.KeyFilter("building", "amenity", "shop"))
    for o in fp:
        if isinstance(o, osmium.osm.Node):
            if wanted(o.tags) and inbox(o.location.lat, o.location.lon):
                els.append({"type": "node", "id": o.id, "lat": o.location.lat, "lon": o.location.lon,
                            "tags": {t.k: t.v for t in o.tags}})
        elif isinstance(o, osmium.osm.Area):
            if not wanted(o.tags):
                continue
            rings = []
            for outer in o.outer_rings():
                rings.append([{"lat": n.lat, "lon": n.lon} for n in outer])
            if not rings or not inbox(rings[0][0]["lat"], rings[0][0]["lon"]):
                continue
            tags = {t.k: t.v for t in o.tags}
            if o.from_way():
                els.append({"type": "way", "id": o.orig_id(), "tags": tags, "geometry": rings[0]})
            else:
                els.append({"type": "relation", "id": o.orig_id(), "tags": tags,
                            "members": [{"role": "outer", "geometry": r} for r in rings]})
    OUT.write_text(json.dumps({"elements": els}, separators=(",", ":")))
    nb = sum(1 for e in els if "building" in e["tags"])
    print(f"Done: {OUT.stat().st_size / 1e6:.1f} MB, {len(els)} elements, {nb} buildings", flush=True)


if __name__ == "__main__":
    main()
