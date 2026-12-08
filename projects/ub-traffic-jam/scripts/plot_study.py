#!/usr/bin/env python3
"""Chart scenario results. Usage: plot_study.py <results.csv[,more.csv]> <out.png> [title]"""
import csv
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = [r for f in sys.argv[1].split(",") for r in csv.DictReader(open(f)) if "(reference)" not in r["scenario"]]
levels = [lv for lv in ("low", "medium", "high") if any(r["demand"] == lv for r in rows)]
_code = {}
for r in rows:  # one bar per scenario code (S0, G2...); later files repeat the baseline
    _code.setdefault(r["scenario"].split()[0], r["scenario"])
scen = list(_code.values())
rows = [r for r in rows if r["scenario"] in scen]
colours = ["#9ca3af", "#60a5fa", "#f59e0b", "#16a34a", "#a855f7", "#0f766e", "#ef4444", "#1e3a8a", "#ca8a04"]
fig, axes = plt.subplots(1, 2, figsize=(15, 5.5), dpi=150)
w = 0.8 / len(scen)
for k, (metric, label) in enumerate([("avg_delay_s", "Average delay per trip (s) — lower is better"),
                                     ("done_pct", "Trips completed (%) — higher is better")]):
    ax = axes[k]
    for i, s in enumerate(scen):
        vals = []
        for lv in levels:
            r = next(x for x in rows if x["demand"] == lv and x["scenario"] == s)
            vals.append(float(r["avg_delay_s"]) if metric == "avg_delay_s"
                        else 100 * int(r["trips_completed"]) / int(r["trips_demanded"]))
        ax.bar([j + (i - (len(scen) - 1) / 2) * w for j in range(len(levels))], vals, w, color=colours[i % len(colours)], label=s)
    tph = {r["demand"]: r["trips_per_hour"] for r in rows}
    ax.set_xticks(range(len(levels)), [f"{lv}\n({tph[lv]} trips/h)" for lv in levels])
    ax.set_title(label, fontsize=11); ax.grid(axis="y", alpha=.25)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fig.legend(*axes[0].get_legend_handles_labels(), fontsize=8.5, frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.12))
fig.suptitle(sys.argv[3] if len(sys.argv) > 3 else "Sukhbaatar Square ring — SUMO scenario test (synthetic demand, uncalibrated model)", fontsize=13)
fig.savefig(sys.argv[2], bbox_inches="tight", facecolor="white")
print("Saved", sys.argv[2])
