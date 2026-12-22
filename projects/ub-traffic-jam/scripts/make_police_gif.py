#!/usr/bin/env python3
"""GIF of J13/J16, panes stacked: package + hard bus lane with fixed plans (C1) vs the same with an
officer at J13/J16 who only cuts wasted greens (C7), from study_police.py.

Run inside the SUMO Docker image from the project folder, after the studies:
  python3 scripts/make_police_gif.py [demand=60] [peds=600] [seed=1] [minutes=30]
Output: 03-solution-simulation/output/sw-se-package/footbridges-police-<demand>-<peds>.gif (+ PNGs)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import make_footbridge_gif as G  # noqa: E402
import study_police as Q  # noqa: E402

G.D = "03-solution-simulation/output/sw-se-package"
G.BOX, G.PANE, G.STACK, G.SUFFIX = (2800, 1250, 3460, 1560), 1000, True, "-police"
G.TAG = lambda key: f"d{G.DEM}-C1"   # noqa: E731  (same cars, buses, walkers, plans)
sig = [f"{G.D}/d{G.DEM}-C1.{x}.add.xml" for x in ("tls", "sysoffsets", "j13")]
G.EXTRA = {"C1": sig, "C7": sig}
G.VTYPES = {k: f"{G.D}/vtypes-bus.add.xml" for k in ("C1", "C7")}
G.RUNNER = {"C7": lambda cmd: Q.run_with_officers(cmd, "skip-corners", f"{G.D}/bus-bridges.net.xml")}
G.SCEN = [("C1", "bus-bridges", "FIXED SIGNAL PLANS: package + hard bus lane"),
          ("C7", "bus-bridges", "+ 'OFFICER' AT J13/J16: same plan, but a green is cut short when its exit is blocked")]
G.BRIDGE_REF, G.BRIDGE_PANES = "boxed-at-grade", {0, 1}
G.SUBTITLE = "Peace Ave at Sukhbaatar Square: J13 (SW corner, left) and J16 (SE corner, right), north up"
G.CAPTION = f"{G.DEM}% car demand, {G.PEDS} people/h per crossing, seed {G.SEED}"

if __name__ == "__main__":
    G.main()
