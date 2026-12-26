# Demand what-ifs vs junction fixes (corridor model v2, 2026-12-20)

> **Re-run before quoting (note added 2026-12-23).** The peak-spread cases ran for 120 simulated
> minutes and the others for 90, so their gain may come only from the extra time. "Trips done" is a
> share of each scenario's own demand: with 30 % fewer cars (D0 → D3) it rises from 52 to 64 %, while
> the number of trips that finish falls from 3,279 to 2,860. The bus stops have the error described
> [here](chain-failure.md#two-errors-found-in-the-earlier-v2-bus-models).

**Model comparison, not a forecast.** Demand is synthetic and not calibrated; the model jams
even at 42 % of the synthetic demand, so its capacity is too low. Use the ranking, not the
numbers. Script: [`scripts/study_demand_v2.py`](../scripts/study_demand_v2.py),
data: [`results/demand-v2.csv`](results/demand-v2.csv).

## Set-up
Peace Ave corridor model v2, step 0.5 s, m2 drivers, 60 buses/h each way, 3 seeds each.
Reference demand = 60 % of 10,286 trips/h. Cars may use every lane (the bus lane was not
modelled in this run; see [SOLUTION-MAP.md](../SOLUTION-MAP.md#model-gap-the-bus-lane-now-modelled)).

## Results (mean of 3 seeds)

| Scenario | Avg delay (s) | Range | Trips done | Gridlock teleports |
|---|---|---|---|---|
| D0 reference | 722 | 636–857 | 52 % | 1360 |
| D1 −10 % cars | 662 | 612–691 | 55 % | 1210 |
| D2 −20 % cars | 703 | 691–718 | 59 % | 1037 |
| D3 −30 % cars | 689 | 601–765 | 64 % | 870 |
| P1 peak spread 60→90 min | 845 | 709–929 | 64 % | 1423 |
| B1 −15 % cars, +33 % buses | 693 | 546–821 | 58 % | 1177 |
| J1 box kept clear + far-side stops | 601 | 531–741 | 64 % | 1337 |
| C1 J1 + P1 + −10 % cars | 700 | 673–737 | **75 %** | 1321 |

## Findings
1. **Every option helps a bit; none clears the jam** in this model. Gridlock teleports stay
   in the hundreds everywhere.
2. **Junction fixes (J1) and a 30 % car cut (D3) finish the same share of trips (64 %).**
   J1 lowers delay more; D3 cuts gridlock much more (870 vs 1337).
3. **The combined package (C1) is best: 75 % of trips done**, 23 points more than today.
4. **Peak spreading raises average delay** here because more cars are still queued in the
   longer window; it raises trips done as much as D3. Delay per trip is the wrong measure for
   it; total vehicle-hours would be fairer (next run).
5. **This model does not reproduce UB's 2023 odd/even result** (−30 % cars → big drop in
   congestion). Its capacity is too low; calibration comes before trusting demand results.

## Reproduce
```
docker run --rm -v "$PWD":/w -w /w ghcr.io/eclipse-sumo/sumo:latest \
  sh -c 'export SUMO_HOME=/usr/share/sumo; python3 scripts/study_demand_v2.py'
```
