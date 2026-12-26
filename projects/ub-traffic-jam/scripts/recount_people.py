#!/usr/bin/env python3
"""Recount a finished study in people instead of vehicles.

B1 = junction package, C1 = the same package + a hard bus lane (both at 60 % car demand).
Counted in vehicles C1 looks slightly worse. Counted in people it is better, because more
full buses get through.

Needs the trip files written by study_system_package.py (B1) and study_lanes_islands.py (C1),
which are not in git:
  03-solution-simulation/output/sw-se-package/d60-{B1,C1}-s{1,2,3}.trip.xml
Writes 03-solution-simulation/results/people-recount.csv

People per vehicle: street count of Nov 2011 in UB, 1.83 per car and 39.46 per large bus
(JICA 2013, table 3.3.1, https://openjicareport.jica.go.jp/pdf/12119830_01.pdf). There is no
newer count, so two other assumptions are shown as well.
"""
import csv
import pathlib
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1] / "03-solution-simulation"
TRIPS = ROOT / "output" / "sw-se-package"
OUT = ROOT / "results" / "people-recount.csv"
SEEDS = (1, 2, 3)
# (label, people per bus, people per car)
OCCUPANCY = [("2011 street count", 39.46, 1.83), ("emptier buses", 20, 2.0), ("fuller buses", 80, 1.2)]


def finished(tag, seed):
    """Vehicles that reached the end of their trip: (cars, buses)."""
    cars = buses = 0
    for _, e in ET.iterparse(TRIPS / f"d60-{tag}-s{seed}.trip.xml"):
        if e.tag == "tripinfo":
            if e.get("vType") == "bus":
                buses += 1
            else:
                cars += 1
            e.clear()
    return cars, buses


def main():
    rows = []
    for tag in ("B1", "C1"):
        for seed in SEEDS:
            cars, buses = finished(tag, seed)
            row = {"scenario": tag, "seed": seed, "cars": cars, "buses": buses, "vehicles": cars + buses}
            for label, per_bus, per_car in OCCUPANCY:
                row[f"people, {label}"] = round(cars * per_car + buses * per_bus)
            rows.append(row)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    def mean(tag, key):
        v = [r[key] for r in rows if r["scenario"] == tag]
        return sum(v) / len(v)

    for key in list(rows[0])[2:]:
        b, c = mean("B1", key), mean("C1", key)
        wins = sum(rows[i + len(SEEDS)][key] > rows[i][key] for i in range(len(SEEDS)))
        print(f"{key:28s} B1 {b:8.0f}  C1 {c:8.0f}  {100 * (c / b - 1):+5.1f} %   C1 higher in {wins} of {len(SEEDS)} seeds")
    print("Saved", OUT.relative_to(ROOT.parent))


if __name__ == "__main__":
    main()
