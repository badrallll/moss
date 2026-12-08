#!/usr/bin/env python3
"""Chart UB vehicles (NSO) against reported average speeds. Usage: plot_history.py <out.png>"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent.parent / "data" / "processed"
nso = [(int(r["year"]), int(r["registered_vehicles_ub"]) / 1000)
       for r in csv.DictReader(open(here / "ub-vehicles-nso.csv"))]
# earlier vehicle points from reports (see ub-history-milestones.csv)
early = [(2000, 41.0), (2007, 92.7), (2010, 167.8)]
# reported average speeds, midpoint of ranges (see ub-history-milestones.csv)
speed = [(1998, 35), (2001, 40), (2007, 27.5), (2011, 18), (2019, 13)]

fig, ax = plt.subplots(figsize=(11, 5.5), dpi=150)
ax.plot(*zip(*early), "o--", color="#2563eb", alpha=.6)
ax.plot(*zip(*nso), "o-", color="#2563eb", label="Registered vehicles in UB (thousand)")
ax.set_ylabel("Vehicles (thousand)", color="#2563eb"); ax.set_ylim(0, 900)
ax2 = ax.twinx()
ax2.plot(*zip(*speed), "s-", color="#dc2626", label="Average travel speed (km/h)")
ax2.set_ylabel("Average speed (km/h)", color="#dc2626"); ax2.set_ylim(0, 45)
for s in ax.spines.values(): s.set_visible(False)
for s in ax2.spines.values(): s.set_visible(False)
ax.grid(axis="y", alpha=.2); ax.set_xlim(1997, 2026)
fig.legend(loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(.5, .93))
ax.set_title("Ulaanbaatar: vehicles ×19 since 2000, average speed down from ~35 to 13 km/h", pad=34)
fig.text(.01, .01, "Sources: NSO via data.mn (2012–2025), ADB 2025, JICA 2009/2013, World Bank 2021. Speeds are midpoints of reported ranges.",
         fontsize=7, color="#555")
fig.savefig(sys.argv[1], bbox_inches="tight", facecolor="white")
print("Saved", sys.argv[1])
