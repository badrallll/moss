#!/usr/bin/env python3
"""Copy the 3D pages into docs/sim/, where GitHub Pages serves them. Run after changing a 3D page:
  python3 projects/ub-traffic-jam/scripts/publish_sims.py
docs/sim/index.html, view.html and img/ are written by hand; the folders below are replaced each time.
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SIM = ROOT / "projects/ub-traffic-jam/03-solution-simulation"
OUT = ROOT / "docs/sim"
PAGES = {
    "corners": ("post-office-3d", ["index.html", "j16.html", "j17.html", "j18.html"]),
    "square": ("square-3d", ["index.html", "data/map.js", "data/K0.js", "data/B1.js", "data/B3.js", "data/C7.js"]),
    "junction": ("no-signal-junction", ["index.html", "sim.js"]),
    "city": ("city-3d", ["index.html", "meta.json", "roads.json", "buildings.json"]),
}

missing = [str(SIM / src / f) for src, files in PAGES.values() for f in files if not (SIM / src / f).exists()]
if missing:
    raise SystemExit("Build these first, nothing was copied:\n  " + "\n  ".join(missing))
for name, (src, files) in PAGES.items():
    shutil.rmtree(OUT / name, ignore_errors=True)
    size = 0
    for f in files:
        dst = OUT / name / f
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SIM / src / f, dst)
        size += dst.stat().st_size
    print(f"docs/sim/{name}: {len(files)} files, {size / 1e6:.1f} MB")
