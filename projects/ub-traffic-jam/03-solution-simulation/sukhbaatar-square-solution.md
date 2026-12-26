# Sukhbaatar Square ring — engineering solution proposal (v0.2, 2026-12-08)

> **Superseded (note added 2026-12-23).** This is the first model (v1). It had missing signals, wrong lanes
> at J16 and jams that locked up at junctions and never cleared ([calibration log](peace-ave-calibration.md)).
> The one-way loop, its best option, made things worse once pedestrians were added
> ([sw-se-package.md](sw-se-package.md)). Kept as a record; do not use it for a proposal.

**Status: first model test. Directional, not yet calibrated.** Numbers below come from a SUMO
model with synthetic demand. They show *which designs work and why*; the size of the gain must be
confirmed with real counts and signal plans (see "Before this goes to the city").

## 1. Problem

Five signalised junctions on a small ring around the square (J13, J16–J19 in
[hotspots.csv](../02-research/hotspots.csv)), only **200–600 m apart**. Peace Avenue runs along the
south side. Two failure mechanisms make the whole ring lock up:

1. **Queue spillback.** At peak, demand on some approaches exceeds what one green can clear, so a
   leftover queue grows every cycle. With only ~30–40 cars of storage per lane between corners
   (200–300 m), the queue soon reaches the junction behind it and blocks it. A long cycle makes this
   worse: more cars arrive per red, and each corner's queue gets less chance to clear before the
   next platoon arrives.
2. **Box blocking.** Drivers enter the junction on green even when the exit is full; they stop
   inside it and block the cross street's green (JICA 2022 notes no all-red clearance and frequent
   manual police control at UB junctions).

## 2. What we tested

Model: SUMO network of the square + ~500 m around it (from OpenStreetMap), 13 signal groups.
Demand: random trips entering mostly at the area's edge, at 3 levels (3,600 / 5,143 / 7,200 trips
per hour), same trips in every scenario. Script: [`scripts/study_square.py`](../scripts/study_square.py).

| Scenario | What changes |
|---|---|
| S0 today | Fixed 90 s cycle, signals not coordinated, drivers may stop inside the junction |
| S1 | **Webster-optimised cycle and green splits, 3 s yellow + 2 s all-red, coordinated offsets (green wave)** |
| S2 | **Box junction enforced** — no entry unless the exit is clear |
| S3 | S1 + S2 |
| S4 | Traffic-actuated signals + box enforced |

## 3. Results

![results](results/sukhbaatar-square.png)

| Demand | Today (S0) | Best design | Delay per trip | Trips completed |
|---|---|---|---|---|
| 3,600/h | 491 s, 69 % done | **S3 retime + box** | **−64 %** (179 s) | **100 %** |
| 5,143/h | 912 s, 39 % done | **S2 box enforced** | **−59 %** (373 s) | **78 %** |
| 7,200/h | 1,002 s, 24 % done | **S3 retime + box** | −29 % (710 s) | 51 % |

Full table: [`results/sukhbaatar-square.csv`](results/sukhbaatar-square.csv).

**Findings**

1. **Box enforcement is the single most important measure.** It helps at every demand level and is
   the best measure once the ring is saturated (completed trips roughly double at medium/high demand).
2. **Retiming alone helps only below saturation.** At high demand, S1 alone is *worse* than today —
   better signal timing cannot help while cars block the junctions. Retiming must come *with*
   box enforcement.
3. **The optimiser chose a ~60 s cycle, not 90 s.** Short blocks need short cycles so each
   red's queue fits in the storage between corners. This is the key timing change.
4. **Actuated ("smart") signals (S4) were not better than a well-set fixed plan (S3)** at low demand
   and similar at high demand. Fix the basics before buying technology.
5. **At high demand nothing on the ring alone is enough** — half the trips still don't finish.
   Above ~5,000 trips/h the ring needs demand-side help (see section 5).

Video, today (top) vs clockwise loop (bottom), 30 simulated minutes: [results/media/square-today-vs-loop.gif](results/media/square-today-vs-loop.gif)

![Minute 20](results/media/square-today-vs-loop-20min.png)

## 4. Proposed solution — phase 1 (low cost, weeks)

| # | Measure | Specification | Evidence |
|---|---|---|---|
| 1 | **Yellow box junctions** at J13, J16, J17, J18, J19 | Cross-hatch the full conflict area; "Do not enter unless exit is clear" sign on each approach; enforced by camera (ANPR already used in UB) and fines | S2: delay −20 to −59 %; standard in UK, Hong Kong, NYC "don't block the box" |
| 2 | **Shorter, optimised cycle** | ~60 s cycle (vs 90 s); green splits by Webster from real turning counts; 3 s yellow + **2 s all-red** clearance | S1/S3; JICA 2022: no all-red in UB plans |
| 3 | **Coordinate the 5 signals as one group** | One controller plan with offsets so platoons get successive greens (clockwise around the ring and along Peace Ave) | S1/S3 |
| 4 | **No manual police override** except emergencies | Police enforce the box instead of switching lights | JICA 2022 |
| 5 | **Pilot, then measure** | 2 weeks before / 2 weeks after: travel-time runs and queue counts on all approaches | — |

## 5. Phase 2 — change how traffic moves through the corners (tested)

All options below **include phase 1** (60 s coordinated timing + yellow box), so the difference is
the geometry alone. Script: [`scripts/study_square_geometry.py`](../scripts/study_square_geometry.py).

| Option | What changes |
|---|---|
| G1 | **Ban left turns and U-turns** at the 4 corners (16 movements) — drivers go right around the block instead |
| G2 | **One-way loop, clockwise**: Sükhbaatar St northbound (W side), Sambuu St eastbound (N side), University St southbound (E side). Peace Ave stays two-way |
| G3 | Same loop **anticlockwise** |
| G4 | G1 + G2 |

![geometry results](results/sukhbaatar-square-geometry.png)

| Demand | Phase 1 only (S3) | G1 left bans | **G2 clockwise loop** | G3 anticlockwise | G4 bans + loop |
|---|---|---|---|---|---|
| 3,600/h — delay | 179 s | 152 s | 161 s | 372 s ✗ | **64 s** |
| 5,143/h — delay | 500 s | 622 s | **364 s** | 477 s | 408 s |
| 5,143/h — trips done | 72 % | **86 %** | 81 % | 62 % | 76 % |
| 7,200/h — delay | 710 s | 1,013 s ✗ | 761 s | 763 s | **698 s** |

Full table: [`results/sukhbaatar-square-geometry.csv`](results/sukhbaatar-square-geometry.csv).

**Findings**

1. **The clockwise one-way loop (G2) is the most robust geometric fix.** Compared with today it cuts
   delay by **67 % at low and 60 % at medium demand**; compared with phase 1 alone a further −10 to −27 %.
   In the animation at 20 min: 253 cars in the area, 34 % stopped, 26 km/h — vs today 823 cars,
   87 % stopped, 5 km/h.
2. **Direction matters.** Mongolia drives on the right, so a **clockwise** loop keeps the square on
   the driver's right: circulating traffic only turns right at the corners and never crosses
   oncoming traffic. The **anticlockwise** loop forces left turns at every corner and was *worse*
   than phase 1 alone.
3. **Left-turn bans alone (G1)** finish the most trips at medium demand but raise average delay
   (longer detours through already-busy streets) and fail at high demand. Use them only with the loop.
4. **Bans + loop (G4)** is excellent at light traffic (−64 % vs phase 1) but not clearly better than
   G2 at medium demand.
5. **At 7,200 trips/h no geometry helps much** — the ring is simply over capacity. That level needs
   demand reduction (bus priority on Peace Ave, parking policy, staggered hours).

**Recommended phase 2:** pilot the **clockwise one-way loop** (signs, markings, signal plan change;
reversible within a day if it fails), then consider adding left-turn bans at the two Peace Ave
corners only.

**Still to model:** pedestrian crossing phases and mid-block signals on Peace Ave; parking/taxi
clearance within 50 m of each corner (needs field survey); bus routes affected by the one-way loop.

## 6. Before this goes to the city — what's missing

1. **Turning-movement counts** at the 5 junctions, 15-min intervals, 07–10 and 17–20, 2 weekdays.
2. **Current signal plans** (cycle, phases, timings) from the Traffic Control Centre (ЗХУТ).
3. **Queue lengths** and **travel times** around the ring at peak (for calibration).
4. **Check the model network** against reality: lane counts and allowed turns at each corner (OSM
   may be wrong); the model still shows some gridlock even at low demand, partly from network errors.
5. Re-run the study with real demand (`routeSampler.py` from the counts) and report gains with
   ranges, not single numbers.

## Limits of this test

Synthetic demand (random trips), uncalibrated network from OSM, SUMO driver behaviour, one random
seed. Treat the **ranking** of scenarios as the result, not the exact percentages.
