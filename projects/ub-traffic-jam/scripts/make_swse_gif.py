#!/usr/bin/env python3
"""GIF of the SW (J13) and SE (J16) corners of Sukhbaatar Square, panes stacked:
today (K0) vs the J13/J16 package + all square footbridges (K5), from study_sw_se_package.py.
Drawing code is make_footbridge_gif.py; this only sets the scene.

Run inside the SUMO Docker image from the project folder, after the study:
  python3 scripts/make_swse_gif.py [demand=60] [peds=600] [seed=1] [minutes=30]
Output: 03-solution-simulation/output/sw-se-package/footbridges-swse-<demand>-<peds>.gif (+ PNGs)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import make_footbridge_gif as G  # noqa: E402

G.D = "03-solution-simulation/output/sw-se-package"
G.BOX, G.PANE, G.STACK, G.SUFFIX = (2800, 1250, 3460, 1560), 1000, True, "-swse"
G.TAG = lambda key: f"d{G.DEM}-{key}"   # noqa: E731
G.SCEN = [("K0", "today-at-grade", "TODAY: people at street level, box blocked, bus stop at J13 stop line"),
          ("K5", "boxed-bridges", "PACKAGE: box kept clear + bus stop past J13 + J13/J16 coordinated + footbridges")]
G.SUBTITLE = "Peace Ave at Sukhbaatar Square: J13 (SW corner, left) and J16 (SE corner, right), north up"
G.CAPTION = f"{G.DEM}% car demand, {G.PEDS} people/h per crossing, seed {G.SEED}"

if __name__ == "__main__":
    G.main()
