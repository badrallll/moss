# Fixing the corridor as a system (model v2 + pedestrians, 2026-12-22)

> **Re-run before quoting (note added 2026-12-23).** The *today* case (B0) used 10 m bus stops for
> 12 m buses, so the gains over today may be overstated ([details](chain-failure.md#two-errors-found-in-the-earlier-v2-bus-models)).
> "Trips done" is also a share of each scenario's own demand: with 30 % fewer cars (B1 → B3) it
> rises from 75 to 91 %, while the number of vehicles that finish falls from 4,666 to 4,049.

**Question:** fixing one junction moves the jam to the next (J16 → J13 → J05, `sw-se-package.md`).
What fixes the corridor as a whole?

**Short answer: fix every junction with the same rules *and* take some cars off the road.
Neither works alone.**

| 60 % car demand | Trips done | Delay s/trip | Gridlock teleports |
|---|---:|---:|---:|
| B0 today | 49 % (47–51) | 732 | 1,594 |
| B4 30 % fewer cars, no junction work | 66 % (65–69) | 715 | 882 |
| B1 junction package everywhere | 75 % (73–78) | 614 | 1,062 |
| B2 package + 15 % fewer cars | 81 % (80–81) | 462 | 737 |
| **B3 package + 30 % fewer cars** | **91 % (89–93)** | **451** | **452 (−72 %)** |

- Fewer cars alone (B4) barely change delay (715 vs 732 s): the junctions still lock up, just later.
- The junction package alone (B1) gets 3 in 4 trips done, but delay is still ~10 min per trip.
- Together (B3) 9 in 10 trips finish, delay drops by 38 % and gridlock by 72 %. At 40 % car
  demand the package + 15 % fewer cars already gets 97 % with delay 329 s (vs 727 s today).
- No seed ranges overlap between B0, B1 and B3.

![Peace Ave corridor: today vs system package + 30 % fewer cars (60 % demand, seed 1)](results/media/system-package.gif)

`python3 scripts/make_system_gif.py 60 600 1 30`. At 20 min: 80 % of vehicles stopped today vs
60 %; the north side of the square, J16 and the big junction north-west of J05 clear; the queue
westbound into J13 is what remains.

## Why a system, not junction by junction

Of the model's 32 signal programs only J13 used bad split phasing (`sw-se-package.md`, K7); the
guessed plans elsewhere are standard. The jam moves because the corridor carries more cars than
its junctions can pass, so whichever junction is next takes the queue. Fixing all junctions with
the same rules lifts the whole corridor's capacity at once; fewer cars keep it below that capacity.

## Scenarios

Model v2 with pedestrians round Sukhbaatar Square (600 people/h per crossing), car demand 40 %
and 60 % of 10,286 trips/h, seeds 1–3.

| | What |
|---|---|
| B0 | today (= K0 in `sw-se-package.md`) |
| B1 | junction package everywhere: box kept clear on every junction; bus stops past J13 and J01; every signal re-timed to its traffic (SUMO `tlsCycleAdaptation`, Webster, 60–120 s cycles) and coordinated as a green wave (`tlsCoordinator`); J13's new plan (K7); square footbridges |
| B2 | B1 with 15 % fewer cars |
| B3 | B1 with 30 % fewer cars |
| B4 | today with 30 % fewer cars (demand alone) |

Fewer cars = the same trips thinned with the same seed (as `demand-v2.md`); buses and walkers
unchanged. Trips done is a share of each scenario's own demand.

## Results (mean of 3 seeds; per-seed range for trips done)

| Cars | Scenario | Delay s/trip | Trips done | Gridlock | J13 veh/h | J16 veh/h |
|---|---|---:|---:|---:|---:|---:|
| 40 % | B0 today | 727 | 70 % (64–79) | 835 | 501 | 580 |
| 40 % | B1 package | 457 | 91 % (89–92) | 438 | 772 | 874 |
| 40 % | B2 package, −15 % cars | 329 | 97 % (96–97) | 238 | 807 | 939 |
| 40 % | B3 package, −30 % cars | 248 | 98 % (97–99) | 151 | 698 | 842 |
| 40 % | B4 today, −30 % cars | 638 | 84 % (82–85) | 490 | 483 | 543 |
| 60 % | B0 today | 732 | 49 % (47–51) | 1,594 | 501 | 588 |
| 60 % | B1 package | 614 | 75 % (73–78) | 1,062 | 894 | 940 |
| 60 % | B2 package, −15 % cars | 462 | 81 % (80–81) | 737 | 813 | 928 |
| 60 % | B3 package, −30 % cars | 451 | 91 % (89–93) | 452 | 808 | 912 |
| 60 % | B4 today, −30 % cars | 715 | 66 % (65–69) | 882 | 516 | 558 |

Per-seed rows: `results/system-package.csv`. J13/J16 veh/h: vehicles leaving approaches that end
within 45 m of the corner during the demand hour.

## What "30 % fewer cars" could mean in practice

Not modelled here, only the result: the share of trips that would have to move to buses, walking,
other times of day or other routes. Options in `SOLUTION-MAP.md` (bus priority and the Peace Ave bus
lane kept clear, parking pricing in the centre, staggered school/office hours). The 2023 odd/even
rule is the local precedent; the model does not reproduce its effect yet (needs calibration).

## Limits

- Signal plans are SUMO's re-timing of netconvert's guesses, not the real ЗХУТ timings.
- Pedestrian volume assumed (600 people/h per crossing); bus lane not modelled; demand not
  calibrated. Read as a comparison between options, not a forecast.
- J05's point in `hotspots.csv` is ~205 m off the junction (`02-research/hotspots/J05.md`).

## Reproduce

```
python3 scripts/study_sw_se_package.py     # nets, walkers, K0 (~33 min)
python3 scripts/study_j13_rephase.py       # J13 plan (K7)
python3 scripts/study_system_package.py    # B1–B4 (~14 min)
python3 scripts/make_system_gif.py 60 600 1 30
```
