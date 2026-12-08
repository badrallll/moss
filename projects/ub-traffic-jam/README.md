# 001 — UB traffic jam problem

**Status:** Stage 1 — Understand · started 2026-12-08

## Problem
Ulaanbaatar has heavy congestion at peak hours. Before proposing fixes we need to
know *where*, *when*, *how bad* and *why* — with data, not opinion.

## Plan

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

## Data
See [data/README.md](data/README.md). Scripts in [scripts/](scripts/).
