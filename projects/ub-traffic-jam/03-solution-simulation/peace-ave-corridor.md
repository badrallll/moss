# Peace Ave corridor, West 4-way to East 4-way: scenario test (v0.1, 2026-12-08)

> **Superseded (note added 2026-12-23).** This is the first model (v1). It had missing signals, wrong lanes
> at J16 and jams that locked up at junctions and never cleared ([calibration log](peace-ave-calibration.md)).
> The one-way loop, its best option, made things worse once pedestrians were added
> ([sw-se-package.md](sw-se-package.md)). Kept as a record; do not use it for a proposal.

Status: **model result, not a field measurement.** Demand is synthetic and the model is not
calibrated. Treat the numbers as a comparison between options, not as a forecast.

## Why

The [Sukhbaatar Square study](sukhbaatar-square-solution.md) tested the square's 4 corners in a
small box. Queues there spill back along Peace Avenue, so we widened the model to the whole
central corridor: Баруун 4 зам (J05) to Зүүн 4 зам (J01), including the square (J13, J16–J19)
and Бөхийн өргөө (J14).

## Set-up

| Item | Value |
|---|---|
| Area | 106.8935–106.9450 E, 47.9095–47.9255 N (about 3.9 × 1.8 km) |
| Network | cut from `output/ub.net.xml` (OSM, SUMO 1.28) |
| Demand | 10,286 trips/h, weighted onto arterials (trunk/primary ×20, secondary ×10, tertiary ×3, residential ×0.1) |
| Run | 90 min simulated (5,400 s); teleport after 300 s stuck = gridlock |
| Scenarios | S0–S4 (signals and box), G1–G4 (square geometry), same as the square study |

The first run used uniform random demand and jammed side streets that are not the real
problem. That run is kept as `output/corridor-random-demand/` for reference.

## Results (medium demand, 10,286 trips/h)

![Corridor results](results/peace-ave-corridor.png)

| Scenario | Avg delay | Trips done | Gridlock teleports |
|---|---:|---:|---:|
| S0 today (fixed 90 s, box blocked) | 794 s | 2,770 (27 %) | 2,923 |
| S1 Webster timing + all-red + green wave | 813 s | 2,995 (29 %) | 2,760 |
| S2 box junction enforced | 743 s | 5,192 (50 %) | 2,787 |
| S3 S1 + S2 | 825 s | 4,795 (47 %) | 2,914 |
| S4 actuated signals + box | 744 s | 4,992 (49 %) | 2,822 |
| G1 S3 + left-turn bans at 4 corners | 908 s | 4,344 (42 %) | 3,181 |
| **G2 S3 + clockwise one-way loop** | **654 s** | **5,298 (52 %)** | **2,612** |
| G3 S3 + anticlockwise loop | 611 s | 4,891 (48 %) | 2,845 |
| G4 S3 + left bans + clockwise loop | 635 s | 5,094 (50 %) | 2,658 |

Raw data: `results/peace-ave-corridor.csv`, `results/peace-ave-corridor-geometry.csv`.

Timeline from the video (`make_video.py G2 medium 30`):

| Minute | Today: cars / stopped / speed | G2: cars / stopped / speed |
|---:|---|---|
| 5 | 670 / 37 % / 31 km/h | 609 / 37 % / 30 km/h |
| 10 | 1,105 / 72 % / 14 km/h | 894 / 52 % / 22 km/h |
| 15 | 1,557 / 82 % / 7 km/h | 1,134 / 64 % / 16 km/h |
| 20 | 2,111 / 90 % / 5 km/h | 1,462 / 84 % / 8 km/h |
| 25 | 2,667 / 92 % / 4 km/h | 1,887 / 86 % / 6 km/h |

Video, today (top) vs clockwise loop (bottom), 30 simulated minutes: [results/media/corridor-today-vs-loop.gif](results/media/corridor-today-vs-loop.gif)

![Minute 20](results/media/corridor-today-vs-loop-20min.png)

## What it shows

1. **Box enforcement is the biggest single lever on the corridor too.** Keeping junctions
   clear nearly doubles throughput (27 % → 50 % of trips done). This matches the square study.
2. **Retiming alone does nothing** (S1 ≈ S0). Coordinated timing only pays off when boxes
   stay clear.
3. **The clockwise loop (G2) is still the best overall**: most trips completed and about
   18 % less delay than today. The anticlockwise loop has slightly lower delay but finishes
   fewer trips, so it moves less traffic.
4. **Left-turn bans alone (G1) make it worse**: the detours add load to the next junctions.
5. **The corridor is over capacity at this demand.** Even the best option finishes only
   about half the trips in 90 minutes, and by minute 20 most cars are stopped in both runs.
   Junction fixes buy time; they do not remove the jam. Demand measures (bus priority,
   parking, plate days, staggered hours — see [similar cases](../01-understand/similar-cases.md))
   are needed as well.
6. **Where it jams in G2**: Peace Ave west of the square towards the Officers'/West 4-way
   side, the diagonal approaches from the south-west, and the road south-east from the
   square. The square itself flows. The next study should target those links.

## The square's south side stays jammed (2026-12-08)

Contributors noticed in the video that the square's south side (Peace Ave, Central Post
Office to the SE corner) is busy in every scenario. We measured each side and each corner
queue for the first 30 minutes (`scripts/square_side_load.py`, `results/square-side-load.csv`).

| Place | Today: cars on it / stopped / speed | Clockwise loop: cars / stopped / speed |
|---|---|---|
| South side (Peace Ave) | 84 / 91 % / 1.7 km/h | 29 / 86 % / 4.5 km/h |
| East side | 42 / 87 % / 3.1 km/h | 30 / 83 % / 5.3 km/h |
| North side | 68 / 93 % / 1.3 km/h | 5 / 33 % / 25.9 km/h |
| West side | 31 / 88 % / 4.0 km/h | 6 / 67 % / 16.5 km/h |
| Queue into SE corner | 72 / 89 % | 44 / 82 % |
| Queue into SW corner | 16 / 94 % | 7 / 95 % |

- Today all four sides are stopped about 90 % of the time, which matches local reports.
- The loop clears the north and west sides, but **the south and east sides stay jammed.**
- About 3,100 planned trips use the south side in both scenarios. The loop does not change
  that, because Peace Ave is the main east–west through road and stays two-way.
- The SE corner has the longest queue in both runs. It has 15 incoming lanes, and in the
  loop the southbound east side also empties into it.

Next to test: simplify the SE corner's phases and movements; move east–west through traffic
to parallel streets so it does not cross the square; and remove kerbside stopping near the
Central Post Office.

## Limits

- Synthetic origin–destination demand; real counts from ЗХУТ or TomTom/Google speeds are
  needed to calibrate.
- Signal plans are guessed from OSM plus Webster, not the city's actual plans.
- No buses, pedestrians, parking manoeuvres or illegal stopping, which are big causes in UB.
- One demand level and one random seed; differences under about 5 % may be noise.

## Reproduce

```sh
docker run --rm -v "$PWD":/w -w /w ghcr.io/eclipse-sumo/sumo:latest sh -c '
  export STUDY_OUT=03-solution-simulation/output/corridor \
         STUDY_RES=03-solution-simulation/results/peace-ave-corridor.csv \
         STUDY_GEO_RES=03-solution-simulation/results/peace-ave-corridor-geometry.csv \
         STUDY_BOX=106.8935,47.9095,106.9450,47.9255 STUDY_SCALE=2.0 \
         STUDY_LEVELS=medium STUDY_ARTERIAL=1
  python3 scripts/study_square.py && python3 scripts/study_square_geometry.py &&
  python3 scripts/make_video.py G2 medium 30'
```
