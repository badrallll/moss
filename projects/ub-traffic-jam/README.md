# 001 — UB traffic jam problem

**Status:** Stage 1 — Understand · started 2026-12-08

## Problem
Ulaanbaatar has heavy congestion at peak hours. Before proposing fixes we need to
know *where*, *when*, *how bad* and *why* — with data, not opinion.

## Plan

How each stage is done and when it is good enough: [ENGINEERING-PLAN.md](ENGINEERING-PLAN.md).

### Stage 1 — Understand the problem → [01-understand](01-understand/)
Measure congestion across the city, find the hotspots, rank them.
**Gate:** if congestion is clearly concentrated at identifiable junctions / road
sections (visible in data), go to Stage 2. If not, rethink the scope.

### Stage 2 — Research every jamming section and traffic light → [02-research](02-research/)
One research file per hotspot: geometry, signal timing, volumes, causes.
**Gate:** every top-ranked hotspot has a documented, evidence-backed cause.

### Stage 3 — Solution and simulation → [03-solution-simulation](03-solution-simulation/)
Build a UB road model (OpenStreetMap → SUMO), calibrate it to today's jams,
then test fixes (signal timing, lane changes, turn bans, bus lanes, …) and
compare before/after.
**Deliverable:** simulated UB map showing jams today vs. with each fix.

## Base network (built 2026-12-08)

![UB road network](data/processed/ub-network.png)

From OpenStreetMap via SUMO: 53,551 road segments, 21,560 junctions, **91 signalised
junctions** (77 signal programs). OSM is missing many of UB's traffic lights and has no
real signal timings yet — see [data gaps](data/README.md#known-gaps).
Rebuild: `scripts/fetch_ub_osm.py` → `scripts/build_sumo_net.sh` → `scripts/plot_net.py`.

## Simulation

**Model results with synthetic demand, not yet calibrated to field data.** Use them to compare
options, not as a forecast. Status of calibration: [peace-ave-calibration.md](03-solution-simulation/peace-ave-calibration.md).

**Peace Ave corridor, West 4-way to East 4-way:** today (top) vs a clockwise one-way loop round
Sukhbaatar Square (bottom), 30 simulated minutes. Details: [peace-ave-corridor.md](03-solution-simulation/peace-ave-corridor.md).

![Peace Ave corridor: today vs clockwise loop](03-solution-simulation/results/media/corridor-today-vs-loop.gif)

**Sukhbaatar Square:** today vs the loop. Details: [sukhbaatar-square-solution.md](03-solution-simulation/sukhbaatar-square-solution.md).

![Sukhbaatar Square: today vs clockwise loop](03-solution-simulation/results/media/square-today-vs-loop.gif)

| Corridor scenarios | Square scenarios | Square geometry options |
|---|---|---|
| ![Corridor results](03-solution-simulation/results/peace-ave-corridor.png) | ![Square results](03-solution-simulation/results/sukhbaatar-square.png) | ![Geometry results](03-solution-simulation/results/sukhbaatar-square-geometry.png) |

**Where the city jams** (hotspots from studies and local reports):

![UB hotspots](data/processed/ub-hotspots.png)

## Data
See [data/README.md](data/README.md). Scripts in [scripts/](scripts/).
