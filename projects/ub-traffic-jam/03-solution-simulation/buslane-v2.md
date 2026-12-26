# Peace Ave bus lane in the model (corridor model v2, 2026-12-20)

> **Re-run before quoting (note added 2026-12-23).** L0 and L1 used 10 m bus stops for 12 m buses,
> and the lane was cut at 10 places, including J13 and J16 ([details](chain-failure.md#two-errors-found-in-the-earlier-v2-bus-models)).
> The peak-spread case (L3) also ran for 120 simulated minutes, the others for 90.

**Model comparison, not a forecast** (demand not calibrated). Script:
[`scripts/study_buslane_v2.py`](../scripts/study_buslane_v2.py), data:
[`results/buslane-v2.csv`](results/buslane-v2.csv).

## Why
Peace Ave's first (kerb) lane is bus-only, all day, both directions, along the whole avenue,
and cameras fine cars in it (reported by Badral, 2026-12-20). OpenStreetMap tags it on only
17 ways, and models v1/v2 let cars use every lane. This run adds the lane: the kerb lane of
all 68 Peace Ave ways is tagged bus-only, giving **8.6 km of bus-only lane** in the network.

## Results (60 % demand, mean of 3 seeds)

| Scenario | Avg delay (s) | Range | Trips done | Gridlock teleports |
|---|---|---|---|---|
| L0 no bus lane (cars use it; = lane not enforced) | 703 | 672–724 | 53 % | 1362 |
| L1 bus lane kept clear (today, cameras) | 592 | 564–628 | 56 % | 1121 |
| L2 L1 + junction boxes kept clear | **515** | 496–538 | 69 % | 1040 |
| L3 L2 + peak spread 60→90 min | 636 | 594–710 | 77 % | 1088 |
| L4 L2 + 20 % fewer cars | 549 | 525–586 | **78 %** | **740** |

Collisions: 0–1 per run.

## Findings
1. **A bus lane kept clear does not make cars slower in this model; it makes everyone a
   little faster** (delay −16 %, gridlock −18 % vs L0). Taking a lane from cars was expected to
   hurt them. Likely reasons, not yet tested one by one:
   - buses stopping in the kerb lane no longer block cars behind them;
   - cars no longer weave into and out of the kerb lane at stops and junctions;
   - in a gridlocked network, the limit is the junctions, not the lanes between them.
   **To check:** how right turns are handled (cars must cross the bus lane to turn right; SUMO
   may model this more kindly than reality) before using this result in public.
2. **Bus lane + yellow box is the best single package for delay** (515 s, −27 % vs L0).
3. **Adding a demand measure lifts trips done to 77–78 %.** Cutting cars 20 % also cuts gridlock
   the most (−46 % vs L0).
4. The message for enforcement: **"cars out of the bus lane" and "keep the box clear" are the
   two cheapest measures, and in this model they help car drivers too.**

## Limits
Synthetic, uncalibrated demand; the model jams even at lower demand. Taxis are treated as cars
(not allowed in the lane). Delay is averaged over finished trips only. Single corridor; side
streets are simplified.

## Reproduce
```
docker run --rm -v "$PWD":/w -w /w ghcr.io/eclipse-sumo/sumo:latest \
  sh -c 'export SUMO_HOME=/usr/share/sumo; python3 scripts/study_buslane_v2.py'
```
