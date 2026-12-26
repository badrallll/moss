# What-if scenarios on corridor model v2 (2026-12-20)

> **Re-run before quoting (note added 2026-12-23).** The *today* case (W0) used 10 m bus stops for
> 12 m buses ([details](chain-failure.md#two-errors-found-in-the-earlier-v2-bus-models)). The gain of the
> one-way loop (W5) turned into a loss once pedestrians were added ([sw-se-package.md](sw-se-package.md)).

Status: **model comparison, not a forecast.** Demand is not calibrated yet; the model still
gridlocks heavily even at 40 % demand. Read the numbers as "better or worse than today in the
same model", not as real minutes.

## Why

The [satellite check of the hotspots](../02-research/hotspots/README.md) suggested three cheap
fixes on Peace Ave: keep junction boxes clear, move bus stops from just before the junction to
just after it (J13 westbound, J01 eastbound), and coordinate the signals. This study tests them
on model v2, together with the clockwise one-way loop round Sukhbaatar Square (G2), the best
option in the [v1 corridor study](peace-ave-corridor.md).

## Set-up

| Item | Value |
|---|---|
| Network | corridor v2 (`build_corridor_v2.py`: Peace Ave signals J05–J13, west edge 106.880, J16 lanes) |
| Drivers | m2: minGap 2.0 m, tau 0.9 s; **step 0.5 s** (v1 used 1 s, which made cars collide) |
| Buses | 60/h each way on Peace Ave, 30 s dwell, stopping in the kerb lane |
| Demand | 40 % and 60 % of 10,286 trips/h (same sampled trips in every scenario) |
| Runs | 90 min simulated, 3 seeds each; teleport after 300 s stuck = gridlock |

| Scenario | What changes |
|---|---|
| W0 today | fixed 90 s signals, box not kept clear, bus stops just before J13 (WB) and J01 (EB) |
| W1 | junction boxes kept clear (yellow box enforced) |
| W2 | bus stops moved just past J13 and J01 |
| W3 | W1 + W2 |
| W4 | W3 + Webster cycle/splits, 2 s all-red, green-wave offsets |
| W5 | W4 + clockwise one-way loop round Sukhbaatar Square |

## Results (mean of 3 seeds; range in brackets)

| Scenario | 40 %: trips done | 40 %: delay/trip | 60 %: trips done | 60 %: delay/trip |
|---|---:|---:|---:|---:|
| W0 today | 71 % (69–74) | 672 s | 52 % (50–55) | 722 s |
| W1 box kept clear | **79 %** (78–79) | 543 s | **63 %** (61–64) | 597 s |
| W2 far-side bus stops | 74 % (72–77) | 676 s | 54 % (51–58) | 733 s |
| W3 box + far-side | 77 % (77) | 505 s | 64 % (63–66) | 601 s |
| W4 W3 + signal timing | 80 % (80–81) | 534 s | 67 % (66–69) | 572 s |
| W5 W4 + clockwise loop | **96 %** (95–97) | 330 s | **82 %** (74–91) | 638 s |

Collisions: 0 in every run except W5 at 60 % (3 in one seed). Raw data: `results/whatif-v2.csv`.

## What it shows

1. **Keeping the box clear is the most reliable single fix**: +8 to +11 points of trips
   completed and about 18 % less delay, in every seed. Same as the v1 studies.
2. **Moving the two bus stops past the junction did not show a clear effect** (+2 to +3
   points, inside the seed spread). The model has only two bus lines and two stops; real Peace
   Ave has many lines and the satellite showed 7–8 buses queued at J13. A far-side stop also
   holds buses at the junction exit, which matters when the box is not kept clear. Needs a
   proper bus model (all lines, real stop positions) before judging.
3. **Signal timing adds a little on top of the box** (+3 points).
4. **The clockwise loop is still the biggest lever** (96 % vs 71 % done at 40 % demand), but it
   varies a lot between seeds at 60 % (74–91 %). It is also the biggest change for drivers.
5. **Even the best set-up leaves hundreds of gridlock teleports** at 40 % demand. Junction fixes
   buy capacity; they do not remove the jam. Demand calibration (Stage 1 data: issues #1, #2)
   comes next.

## Limits

- Demand not calibrated (see `peace-ave-calibration.md`); 40 % / 60 % were chosen because 100 %
  gridlocks every scenario.
- Buses are simplified (2 lines, 1 stop each way). Bus lane on Peace Ave EB before J16 not modelled.
- Signal plans are netconvert guesses, not the real UB plans.

## Reproduce

```
docker run --rm -v "$PWD":/w -w /w ghcr.io/eclipse-sumo/sumo:latest \
  sh -c 'export SUMO_HOME=${SUMO_HOME:-/usr/share/sumo}; python3 scripts/study_whatif_v2.py'
```
About 20 minutes on 6 cores. `WHATIF_SCALES`, `WHATIF_SEEDS`, `WHATIF_JOBS` change the set-up.
