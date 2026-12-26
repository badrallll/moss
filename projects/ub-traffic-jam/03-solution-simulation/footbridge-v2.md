# What-if: footbridges over Peace Ave (model v2, 2026-12-22)

> **Re-run before quoting (note added 2026-12-23).** These runs use the same bus-stop code as the runs
> with a confirmed error ([details](chain-failure.md#two-errors-found-in-the-earlier-v2-bus-models)). Every
> scenario here has it, so the comparison is even, but the numbers may change.

**Question:** if the two signalised zebra crossings on Peace Ave between J05 and J13 were
replaced by pedestrian footbridges, would traffic on the corridor improve?

**Short answer: not measurably in this model.** Every difference between scenarios (±3 points of
trips done, ±60 s delay) is smaller than the spread between seeds of the same scenario
(e.g. today at 40 %: 587–834 s). The corridor's jams come from the big junctions (J13, J16, J01)
and the bus stops, not from these two mid-block lights.

## Sites

| Bridge | Replaces (OSM) | Side street sharing the light | Span in 3D |
|---|---|---|---|
| FB-W ~106.9024 E | signalised zebra 1247498089 + 8047231661 | Namnansuren St (Сайн ноён хан Намнансүрэнгийн гудамж) | 26 m |
| FB-E ~106.9064 E | signalised zebra 8995081815 + 8995081814 | Tserendorj St (Хичээнгүй сайд Цэрэндоржийн гудамж) | 25 m |

Both lights also serve a side street, so a bridge does **not** remove the light: it only removes
the minimum red people need to walk across. That is how it is modelled.

## Scenarios

The model has no pedestrians. People crossing are represented by the minimum side-street green.

| | Signals at the two sites |
|---|---|
| F0 today | fixed 90 s, 42 s Peace Ave / 42 s side street (as W0 in `whatif-v2.md`) |
| F1 actuated, no bridge | demand-actuated; side phase 25–42 s (25 s = walking across ~25 m) |
| F2 bridge west | west site side phase 5–42 s (only as long as side-street cars need), east as F1 |
| F3 bridge east | east site 5–42 s, west as F1 |
| F4 both bridges | both sites 5–42 s |

Peace Ave phase 20–80 s in F1–F4. Everything else as W0: step 0.5 s, driver type m2, buses with
near-side stops, box not kept clear, 40 % and 60 % of 10,286 trips/h, seeds 1–3.
**Bridge effect = F2/F3/F4 vs F1**; F1 vs F0 is actuation alone.

## Results (mean of 3 seeds)

| Demand | Scenario | Delay s/trip | Trips done | Gridlock teleports |
|---|---|---:|---:|---:|
| 40 % | F0 today | 672 | 71 % | 728 |
| 40 % | F1 actuated, no bridge | 646 | 70 % | 753 |
| 40 % | F2 bridge west | 678 | 74 % | 691 |
| 40 % | F3 bridge east | 590 | 74 % | 634 |
| 40 % | F4 both bridges | 671 | 73 % | 653 |
| 60 % | F0 today | 722 | 52 % | 1,360 |
| 60 % | F1 actuated, no bridge | 679 | 54 % | 1,315 |
| 60 % | F2 bridge west | 720 | 53 % | 1,399 |
| 60 % | F3 bridge east | 664 | 51 % | 1,422 |
| 60 % | F4 both bridges | 684 | 52 % | 1,356 |

0 collisions in all 30 runs. Per-seed rows: `results/footbridge-v2.csv`.

- At 40 % the bridges finish +3–4 points more trips than F1 and have fewer gridlock teleports, but
  the per-seed ranges overlap (F1 70–71 %, F4 71–77 %). At 60 % there is no pattern at all.
- Both bridges together (F4) are not better than one (F3), which also points to noise.
- Compare with the box kept clear (W1, +8–11 points in every seed) and the clockwise loop
  (71→96 %): those are clear effects; the footbridges are not.

## Limits

- Corridor-wide numbers only. A local effect at the two sites (shorter queues between J05 and J13)
  may exist but is drowned out by gridlock at J13/J16/J01. Next step if needed: edge-based
  travel time J05→J13 (the west half that already under-congests vs measurements).
- No pedestrians: the model can't show the cost to people (stairs, longer walk, people who keep
  crossing at grade under the bridge, wheelchair/pram access needs ramps or lifts).
- Signal programs at both sites are guessed by netconvert; real timings still unknown (ЗХУТ letter).
- Demand not calibrated; read as a comparison, not a forecast.

## Reproduce

```
python3 scripts/study_footbridge_v2.py        # in the SUMO Docker image, ~24 min on 6 workers
```

3D: `city-3d/index.html`, layer "Proposed footbridges (what-if)", buttons FB-W / FB-E.
