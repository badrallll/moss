# Chain failure: the square blocks, then the buses lock up (2026-12-23)

**Question:** when Sukhbaatar Square is blocked, buses on the main road are stuck and people wait
outside in the deep cold. How far does it spread, and what breaks the chain?

**Short answer: in this model, a bus lane that stays open *through* the square.** A 20-minute block
triples the average bus wait (1.2 -> 3.6 min; worst place 24 min). With the bus lane free, the
average is 1.5 min, although cars stay jammed.

![Buses standing still: no block, square blocked, and blocked with the bus lane open](results/chain-failure.png)

Model comparison, not a forecast. 40 % car demand (4,109 trips/h), 60 buses/h each way, seeds 1-3.
Peace Ave J13-J16, both directions, slowed to 0.15 m/s from minute 25 to minute 45.

| Scenario | Mean wait, min (seed range) | Longest wait, min | Waits over 10 min | Most buses stopped at once |
|---|---:|---:|---:|---:|
| A0 today, no incident | 1.2 (1.1-1.4) | 7 | 0 % | 34 |
| **A1 square blocked, all lanes** | **3.6 (3.3-3.9)** | **24** | **12 % (11-14)** | **67** |
| **A2 blocked, bus lane free** | **1.5 (1.2-2.0)** | **10** | **1 % (0-2)** | **58** |
| A3 A1 + boxes clear + far-side stops | 3.1 (2.3-3.8) | 21 | 11 % (6-16) | 60 |
| A4 A3 + 80 % of cars told to divert | 3.4 (2.4-4.5) | 22 | 12 % (6-18) | 65 |
| A5 A4 + buses detour | 3.0 (2.4-3.6) | 20 | 9 % (6-12) | 65 |
| A6 boxes clear + far stops, no incident | 1.0 (0.9-1.3) | 6 | 0 % | 31 |

10 min is used as the cold limit: at wind chill -40 to -47 exposed skin can freeze in 5-10 min
([Environment Canada](https://www.canada.ca/en/services/environment/weather/severeweather/wind-chill-index.html)).

## Does this really happen?

- **A closed square is rare but severe.** On 11 January 2025 a rally closed the roads round the square:
  284 of 960 buses were affected, and 129 of them stood for 2-6 hours ([ikon](https://ikon.mn/n/3bnl)).
  For 2026 we found 8 dated closures or blockages at the square in the news. Weekend events such as the
  May marathon closed Peace Avenue too. Only 4 were on working days, and none of those was reported to.
- **The same chain starts on an ordinary icy day.** On Monday 7 December 2026 ice and crashes (19 by
  the bus department's count, 25 by the police's) cut the city's average speed to 8 km/h, from 10-12
  on other days ([ikon](https://ikon.mn/n/3s8d)). The bus department blamed them for long waits on
  M:1, M:3, Ch:7 and Ch:15 ([ikon](https://ikon.mn/n/3s6v)).
- **How cold:** at 08:00 on working days the city weather station reads -25 °C or colder on about 15
  days a winter, -30 or colder on 3, and never -40 (winters 2015/16 to 2024/25, our count of
  [NOAA station 44292](https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database)).
  But -30 °C with a 10 km/h wind feels like about -39, so "-40" is right as a felt temperature.

## What it shows

1. **The chain outlives the block.** Buses stopped: 18 when it starts, 49 when it is cleared, and 65
   at the worst moment, 23 min *after* it is cleared (19 at that time with no incident). Half an
   hour after clearing it is still 52, against 15.
2. **Keeping the bus lane open is the only measure tested that clearly protects waiting people.** It
   is not a full cure: in one of the three runs about 55 buses still stood still.
3. **Clear boxes and far-side stops did not clearly shorten waits during the block** (ranges overlap
   A1), but the road recovers sooner: 17 buses stopped 35 min after clearing, against 47 in A1.
4. **Diverting cars or buses showed no clear extra gain.** About 120 cars were diverted, and the
   streets round the square fill too.

Buses stopped are 5-minute averages of the 3 seeds. An earlier version of this page gave
single-minute readings (56, 69, 39 and 8), which jump with the signals.

## Two errors found in the earlier v2 bus models

- **10 m stops for 12 m buses.** Near-side stops at J13 and J01 sat on 11-15 m edges. Confirmed in
  W0, L0, L1 and K0; other near-side runs use the same code. Far-side runs had 60 m stops, so
  "today vs package" gains in those studies may be overstated. **Re-run before quoting them.**
- **Bus lane cut at 10 places**, including J13 and J16, where the lane was right-turn only and buses
  had to merge with cars. This study lets buses go straight on.

With both fixed (and small changes to the wait measure), mean wait with no incident went from 6.0 to
1.4 min (seed 1).

## Limits

- Wait = next bus of *any* line. People needing one line wait longer.
- One stop per direction; no passenger loads, so full buses are not counted.
- Demand not calibrated; no snow, ice or cold breakdowns. One place and one block length tested.
- A2 assumes the incident leaves the kerb lane free. A2 + clear boxes together was not tested.
- To check on site: can buses really go straight from the bus lane at J13 and J16?

## Reproduce

```
docker run --rm -e CHAIN_SCALES=0.4 -e SUMO_HOME=/usr/share/sumo -v "$PWD":/w -w /w \
  ghcr.io/eclipse-sumo/sumo:latest python3 scripts/study_chain_failure.py    # needs output/corridor-v2
```
Data: `results/chain-failure.csv`, `results/chain-failure-timeline.csv`. Picture:
`uv run --with matplotlib python3 scripts/plot_people.py`.
