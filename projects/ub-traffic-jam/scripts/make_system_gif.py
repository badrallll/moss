#!/usr/bin/env python3
"""GIF of the whole Peace Ave corridor model, panes stacked: today (B0 = K0) vs the system package
with 30 % fewer cars (B3), from study_system_package.py. Drawing code is make_footbridge_gif.py.

Run inside the SUMO Docker image from the project folder, after the study:
  python3 scripts/make_system_gif.py [demand=60] [peds=600] [seed=1] [minutes=30]
Output: 03-solution-simulation/output/sw-se-package/footbridges-system-<demand>-<peds>.gif (+ PNGs)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import make_footbridge_gif as G  # noqa: E402

G.D = "03-solution-simulation/output/sw-se-package"
x0, y0, x1, y1 = G.sumolib.net.readNet(f"{G.D}/today-at-grade.net.xml").getBoundary()
G.BOX, G.PANE, G.STACK, G.SUFFIX = (x0, y0, x1, y1), 1200, True, "-system"
G.TAG = lambda key: f"d{G.DEM}-{key}"   # noqa: E731
G.EXTRA = {"B3": [f"{G.D}/d{G.DEM}-B3.{x}.add.xml" for x in ("tls", "sysoffsets", "j13")]}
G.SCEN = [("K0", "today-at-grade", "TODAY"),
          ("B3", "boxed-bridges", "PACKAGE + 30 % FEWER CARS: boxes clear, signals re-timed + green wave, "
                                  "far-side stops, footbridges")]
G.SUBTITLE = "Peace Ave corridor model, north up"
_net = G.sumolib.net.readNet(f"{G.D}/today-at-grade.net.xml")
G.MORE_LABELS = {"J05": _net.convertLonLat2XY(106.8975, 47.915336), "J01": _net.convertLonLat2XY(106.943235, 47.918971)}
G.CAPTION = f"{G.DEM}% car demand (right: 30 % fewer cars), {G.PEDS} people/h per crossing, seed {G.SEED}"

if __name__ == "__main__":
    G.main()
