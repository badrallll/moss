#!/usr/bin/env python3
"""Download Ulaanbaatar's drivable roads and traffic signals from OpenStreetMap.

Usage: python3 fetch_ub_osm.py [output_path]
Output: OSM XML (default ../data/raw/ub.osm), usable by SUMO's netconvert.
Data is (c) OpenStreetMap contributors, ODbL.
"""
import sys
import urllib.parse
import urllib.request
from pathlib import Path

# Ulaanbaatar bounding box: south, west, north, east (approximate city area)
BBOX = (47.83, 106.70, 48.02, 107.15)
MIRRORS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]

QUERY = f"""
[out:xml][timeout:300];
(
  way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link|living_street|service)$"]({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]});
  node["highway"="traffic_signals"]({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]});
);
(._;>;);
out body;
"""


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data" / "raw" / "ub.osm"
    out.parent.mkdir(parents=True, exist_ok=True)
    data = urllib.parse.urlencode({"data": QUERY}).encode()
    for url in MIRRORS:
        print(f"Downloading UB roads + signals from {url} -> {out} ...")
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": "moss-ub-traffic/0.1"})
            with urllib.request.urlopen(req, timeout=600) as resp, open(out, "wb") as f:
                while chunk := resp.read(1 << 16):
                    f.write(chunk)
            break
        except Exception as e:  # try the next mirror
            print(f"  failed: {e}")
    else:
        sys.exit("All Overpass mirrors failed; try again later.")
    import xml.etree.ElementTree as ET
    root = ET.parse(out).getroot()
    ways = sum(1 for _ in root.iter("way"))
    signals = sum(1 for n in root.iter("node")
                  if any(t.get("k") == "highway" and t.get("v") == "traffic_signals" for t in n.findall("tag")))
    print(f"Done: {out.stat().st_size / 1e6:.1f} MB, {ways} ways, {signals} traffic-signal nodes")

if __name__ == "__main__":
    main()
