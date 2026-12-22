#!/usr/bin/env python3
"""GIF of J13/J16, panes stacked: the system package (B1), + hard bus lane (C1), + fewer lanes at
J13/J16 (C2), from study_lanes_islands.py. Drawing code is make_footbridge_gif.py.

Run inside the SUMO Docker image from the project folder, after the study:
  python3 scripts/make_lanes_gif.py [demand=60] [peds=600] [seed=1] [minutes=30]
Output: 03-solution-simulation/output/sw-se-package/footbridges-lanes-<demand>-<peds>.gif (+ PNGs)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import make_footbridge_gif as G  # noqa: E402

G.D = "03-solution-simulation/output/sw-se-package"
G.BOX, G.PANE, G.STACK, G.SUFFIX = (2800, 1250, 3460, 1560), 1000, True, "-lanes"
G.TAG = lambda key: f"d{G.DEM}-{key}"   # noqa: E731
sig = lambda k: [f"{G.D}/d{G.DEM}-{k}.{x}.add.xml" for x in ("tls", "sysoffsets", "j13")]  # noqa: E731
G.EXTRA = {k: sig(k) for k in ("B1", "C1", "C2")}
G.VTYPES = {k: f"{G.D}/vtypes-bus.add.xml" for k in ("C1", "C2")}
G.SCEN = [("B1", "boxed-bridges", "B1 PACKAGE: boxes clear, signals re-timed + green wave, footbridges; cars may use the kerb lane"),
          ("C1", "bus-bridges", "C1 + HARD BUS LANE: kerb lane buses only (dark-outlined dots = buses)"),
          ("C2", "small-bridges", "C2 + FEWER LANES: J13/J16 approaches cut by one lane, junctions ~16 % smaller")]
G.BRIDGE_REF, G.BRIDGE_PANES = "boxed-at-grade", {0, 1, 2}
G.SUBTITLE = "Peace Ave at Sukhbaatar Square: J13 (SW corner, left) and J16 (SE corner, right), north up"
G.CAPTION = f"{G.DEM}% car demand, {G.PEDS} people/h per crossing, seed {G.SEED}"

if __name__ == "__main__":
    G.main()
