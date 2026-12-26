#!/usr/bin/env python3
"""Two charts about people, not vehicles.

1. How often bus users say their bus comes (World Bank survey, 2023)
   data/processed/ub-bus-frequency-survey.csv -> data/processed/ub-bus-frequency-survey.png
2. Buses standing still when Sukhbaatar Square is blocked (model, study_chain_failure.py)
   03-solution-simulation/results/chain-failure-timeline.csv -> .../results/chain-failure.png

Usage: uv run --with matplotlib python3 scripts/plot_people.py
"""
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path as Shape

ROOT = Path(__file__).resolve().parents[1]
INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, GRAY, PALE = "#257de0", "#f47230", "#8c8c8c", "#c4c8ce"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 13,
                     "text.color": INK, "axes.edgecolor": GRID, "axes.linewidth": 1,
                     "xtick.color": SOFT, "ytick.color": SOFT})


def heading(fig, title, sub, source):
    fig.text(0.04, 0.945, title, fontsize=18, weight="bold", va="top")
    fig.text(0.04, 0.875, sub, fontsize=12.5, color=SOFT, va="top", linespacing=1.45)
    fig.text(0.04, 0.03, source, fontsize=10.5, color=SOFT)


def bar(ax, y, width, height, colour):
    """Horizontal bar: square at the baseline, rounded at the data end."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    box = ax.get_window_extent()
    px = 4 * ax.figure.dpi / 100
    rx, ry = px * (x1 - x0) / box.width, px * abs(y1 - y0) / box.height
    b, t = y - height / 2, y + height / 2
    pts = [(0, b), (width - rx, b), (width, b), (width, b + ry), (width, t - ry), (width, t), (width - rx, t), (0, t), (0, b)]
    codes = [Shape.MOVETO, Shape.LINETO, Shape.CURVE3, Shape.CURVE3, Shape.LINETO, Shape.CURVE3, Shape.CURVE3, Shape.LINETO, Shape.CLOSEPOLY]
    ax.add_patch(PathPatch(Shape(pts, codes), facecolor=colour, edgecolor="none"))


def survey():
    rows = list(csv.DictReader(open(ROOT / "data/processed/ub-bus-frequency-survey.csv")))
    fig = plt.figure(figsize=(9.6, 5.0), dpi=200)
    ax = fig.add_axes((0.215, 0.15, 0.70, 0.56))
    ax.set_xlim(0, 26)
    ax.set_ylim(len(rows) - 0.5, -0.5)
    for i, r in enumerate(rows):
        late = i >= 3
        bar(ax, i, float(r["share_pct"]), 0.46, BLUE if late else PALE)
        ax.text(float(r["share_pct"]) + 0.4, i, f"{float(r['share_pct']):.0f} %", va="center", weight="bold" if late else "normal")
    names = [r["minutes_between_buses"].split(" or ") for r in rows]  # "8 or less" -> "8 min or less"
    ax.set_yticks(range(len(rows)), [" min or ".join(n) if len(n) == 2 else n[0] + " min" for n in names])
    ax.tick_params(axis="y", length=0, labelcolor=INK, pad=8)
    ax.xaxis.set_visible(False)
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    total = sum(int(r["people"]) for r in rows)
    long_wait = sum(int(r["people"]) for r in rows[3:])
    heading(fig, "Nearly half of bus users say their bus comes every 25 minutes or more",
            f"Time between buses at the nearest stop, as {total:,} bus users in Ulaanbaatar estimated it, 20 Nov to 9 Dec 2023.\n"
            f"Blue: 25 minutes or more, {100 * long_wait / total:.1f} % together. Nobody timed the buses.",
            "Source: World Bank, October 2024, question 31. Chart: MOSS.")
    out = ROOT / "data/processed/ub-bus-frequency-survey.png"
    fig.savefig(out, facecolor="white")
    print("Saved", out.relative_to(ROOT))


def chain():
    runs = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader(open(ROOT / "03-solution-simulation/results/chain-failure-timeline.csv")):
        runs[r["run"]][int(r["t_s"]) // 60].append(int(r["buses_stopped"]))

    def line(run):  # mean of the seeds, then a centred 5-minute average
        m = {t: sum(v) / len(v) for t, v in runs[run].items()}
        ts = [t for t in sorted(m) if 10 <= t <= 88]
        return [t - 25 for t in ts], [sum(m[k] for k in range(t - 2, t + 3)) / 5 for t in ts]

    fig = plt.figure(figsize=(9.6, 5.7), dpi=200)
    ax = fig.add_axes((0.075, 0.205, 0.69, 0.54))
    ax.axvspan(0, 20, color="#f1f1f1", lw=0)
    ax.text(10, 78, "square blocked", ha="center", va="top", color=SOFT, fontsize=11.5)
    for run, colour, label in (("d40-A0", GRAY, "No block"), ("d40-A1", ORANGE, "Square blocked"),
                               ("d40-A2", BLUE, "Blocked, bus lane open")):
        x, y = line(run)
        ax.plot(x, y, color=colour, lw=2, solid_capstyle="round", solid_joinstyle="round")
        ax.plot(x[-1], y[-1], "o", ms=8, color=colour, mec="white", mew=2, clip_on=False, zorder=5)
        ax.text(x[-1] + 2.2, y[-1], label, va="center", fontsize=12.5, clip_on=False, linespacing=1.2)
    ax.set_xlim(-15, 63)
    ax.set_ylim(0, 80)
    ax.set_xticks([-10, 0, 10, 20, 30, 40, 50, 60])
    ax.set_yticks([0, 20, 40, 60, 80])
    ax.grid(axis="y", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=6)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel("minutes after the block starts", color=SOFT, labelpad=8)
    heading(fig, "The buses stay stuck long after the square opens again",
            "Buses standing still on Peace Avenue, 5-minute average of 3 model runs.\n"
            "A model with assumed traffic, not a measurement.",
            "Source: MOSS, scripts/study_chain_failure.py. 120 buses an hour, both directions together.")
    out = ROOT / "03-solution-simulation/results/chain-failure.png"
    fig.savefig(out, facecolor="white")
    print("Saved", out.relative_to(ROOT))


if __name__ == "__main__":
    survey()
    chain()
