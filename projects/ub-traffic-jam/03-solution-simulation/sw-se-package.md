# Why J13 and J16 stay jammed, and a package of fixes (model v2 + pedestrians, 2026-12-22)

> **Re-run before quoting (note added 2026-12-23).** The *today* case (K0) used 10 m bus stops for
> 12 m buses, so the gains over today may be overstated ([details](chain-failure.md#two-errors-found-in-the-earlier-v2-bus-models)).

**Question:** in every footbridge scenario the SW (J13) and SE (J16) corners of Sukhbaatar Square
stay jammed. Why, and what clears them?

**Short answer:**
- They are **gridlocked, not short of green time**: J13 passes ~500 vehicles/h from all four
  approaches together. The 265 m link between J13 and J16 fills, each junction blocks the other,
  and the westbound bus stop sits at J13's stop line.
- No single fix is enough except keeping the box clear (+12 points of trips done). Far-side bus
  stops add a little; coordinating the two signals alone does nothing.
- **The package (box clear + bus stop past J13 + J13/J16 coordinated) plus the square footbridges
  works best:** at 60 % car demand trips done 49 % → 72 %, gridlock −31 %, J13 +57 % and J16 +49 %
  vehicles through. The seed ranges do not overlap with today.
- Together the parts do more than apart: bridges alone gave +6 points (`square-footbridges.md`),
  the package alone +14; together +23.
- The clockwise loop, the best fix in the model without pedestrians (`whatif-v2.md`), makes it
  worse here (72 % → 66 %).
- Even with everything, ~9 in 10 vehicles in view are stopped at the 20-min mark and J13 passes
  ~790 vehicles/h: the corners are better, not free. Demand management (`SOLUTION-MAP.md`) is still needed.

![J13 and J16: today vs package + footbridges (60 % cars, 600 people/h, seed 1)](results/media/sw-se-package.gif)

`python3 scripts/make_swse_gif.py 60 600 1 30`. One seed; the GIF shows what a run looks like, the
table is the average. The snapshots look alike (both ~90 % stopped at 20 min): the gain is in how
many vehicles get through, not how the queue looks at one moment.

## Diagnosis (all square bridges, 60 % cars, 600 people/h, first 30 min)

| Approach | Waiting (veh-min) | Occupancy |
|---|---:|---:|
| Into J16 from the east (Peace Ave WB, 280 m) | 492 | 14 % |
| Into J16 from University St (N) | 302 | 27 % |
| Into J16 from J13 (Peace Ave EB) | 201 | 17 % |
| Into J13 from J16 (Peace Ave WB) | 169 | 66 % |

J13 passed ~185 vehicles in 30 min from all approaches together. J13 runs 5 stages in 90 s (17 s
yellow/all-red); J13 and J16 had no common offset.

## Scenarios

Model v2 with pedestrians round the square (as `square-footbridges.md`), 600 people/h per crossing,
car demand 40 % and 60 % of 10,286 trips/h, seeds 1–3.

| | Change |
|---|---|
| K0 | today (people at grade, box not kept clear, near-side bus stops) |
| K1 | box kept clear (all junctions, as W1) |
| K2 | far-side bus stops: WB stop moved past J13 (EB stop past J01 too, as W2) |
| K3 | J13 + J16 coordinated: green-wave offsets from SUMO `tlsCoordinator`, kept for these two programs only |
| K4 | K1 + K2 + K3 |
| K5 | K4 + all square footbridges (south + north) |
| K6 | K5 + clockwise one-way loop round the square |

## Results (mean of 3 seeds; per-seed range for trips done)

| Cars | Scenario | Delay s/trip | Trips done | Gridlock | J13 veh/h | J16 veh/h |
|---|---|---:|---:|---:|---:|---:|
| 40 % | K0 today | 727 | 70 % (64–79) | 835 | 501 | 580 |
| 40 % | K1 box kept clear | 670 | 81 % (78–82) | 753 | 494 | 538 |
| 40 % | K2 far-side bus stops | 764 | 76 % (71–79) | 726 | 497 | 529 |
| 40 % | K3 J13+J16 coordinated | 644 | 74 % (67–80) | 705 | 495 | 616 |
| 40 % | K4 package | 615 | 86 % (83–89) | 584 | 628 | 715 |
| 40 % | **K5 package + bridges** | **489** | **89 % (84–92)** | **464** | **732** | **874** |
| 40 % | K6 K5 + loop | 567 | 84 % (82–88) | 668 | 537 | 561 |
| 60 % | K0 today | 732 | 49 % (47–51) | 1,594 | 501 | 588 |
| 60 % | K1 box kept clear | 685 | 62 % (62–63) | 1,345 | 583 | 567 |
| 60 % | K2 far-side bus stops | 788 | 54 % (51–56) | 1,383 | 494 | 608 |
| 60 % | K3 J13+J16 coordinated | 792 | 51 % (46–54) | 1,545 | 443 | 590 |
| 60 % | K4 package | 766 | 63 % (60–68) | 1,411 | 634 | 709 |
| 60 % | **K5 package + bridges** | **626** | **72 % (68–76)** | **1,103** | **787** | **878** |
| 60 % | K6 K5 + loop | 590 | 66 % (63–70) | 1,341 | 542 | 552 |

J13/J16 veh/h = vehicles that left all approaches ending within 45 m of the corner during the
demand hour (recounted the same way in every net; the loop net splits J13 into two nodes).
Per-seed rows: `results/sw-se-package.csv`.

## Follow-up: J13 fails after the package (K7, 2026-12-22)

With K5, J16 opens up and J13 becomes the bottleneck. Cause: netconvert's guessed J13 plan uses
split phasing: each of the 4 approaches gets its own stage, 15 s green per 90 s, Peace Ave EB and
WB never run together, and the two mid-block lights joined into J13's program (bridged in K5)
still hold red ~77 s per cycle.

K7 = K5 + a new J13 plan (`scripts/study_j13_rephase.py`): Peace Ave through + right both ways
36 s → Peace lefts 10 s → Chinggis/Sükhbaatar through + right 22 s → their lefts 8 s, 3 s yellows,
90 s, same offset; the bridged mid-block links stay green.

| Cars | Scenario | Delay s/trip | Trips done | Gridlock | J13 veh/h | J16 veh/h |
|---|---|---:|---:|---:|---:|---:|
| 40 % | K5 | 489 | 89 % (84–92) | 464 | 732 | 874 |
| 40 % | K7 K5 + J13 replanned | 464 | 87 % (86–90) | 493 | 741 | 765 |
| 60 % | K5 | 626 | 72 % (68–76) | 1,103 | 787 | 878 |
| 60 % | K7 K5 + J13 replanned | **517** | 70 % (70–70) | 1,149 | **823** | 794 |

J13 itself gets better: delay per trip −17 %, more vehicles through, gridlock teleports at J13
284 → 220 (seed 1). But trips done do not rise, because the jam moves on: in K5 and K7 the most
gridlock is at **J05 (West 4-way)**, 365 → 412 teleports (seed 1), then J16 and the NW corner.
Each junction fixed hands the queue to the next one; past this point the corridor needs fewer
cars (demand management, `SOLUTION-MAP.md`) or a J05 fix.

## Limits

- Pedestrian volume assumed (600/h per crossing); counts at J13/J16 still needed.
- Box kept clear and far-side stops are applied as in W1/W2 (box on all junctions; EB stop at J01
  moves too), not only at J13/J16.
- Signal programs are netconvert's guesses; real ЗХУТ timings would change K3 most.
- The loop result is with pedestrians at the remaining corner crossings and simplified buses;
  it reverses the no-pedestrian result and needs a closer look before either is used publicly.
- Demand not calibrated; read as a comparison.

## Reproduce

```
python3 scripts/study_sw_se_package.py      # SUMO Docker image, ~33 min on 6 workers
python3 scripts/make_swse_gif.py 60 600 1 30
```
