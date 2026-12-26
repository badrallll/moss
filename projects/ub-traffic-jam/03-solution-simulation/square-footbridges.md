# What-if: footbridges at Sukhbaatar Square, south and north (model v2, 2026-12-22)

> **Re-run before quoting (note added 2026-12-23).** These runs use the same bus-stop code as the runs
> with a confirmed error ([details](chain-failure.md#two-errors-found-in-the-earlier-v2-bus-models)). Every
> scenario here has it, so the comparison is even, but the numbers may change.

**Question:** if people crossed by footbridge instead of the zebra crossings at the square's corners
(south side: Peace Ave at J13 and J16; north side: Sambuu St at the NW and NE corners), would
traffic improve?

**Short answer: only when many people cross, and then it only removes the delay pedestrians cause.**
- With heavy foot traffic (600 people/h per crossing) and 60 % car demand, people crossing at grade
  cut trips done from 54 % to 49 % and raise gridlock by 13 %. Both sets of bridges bring it back to
  55 % (gridlock −17 % vs today). This is the one result where the seed ranges do not overlap
  (today 47–51 %, both bridges 53–56 %).
- With light foot traffic (200 people/h) or 40 % car demand the differences are within seed noise.
- Bridges cannot beat the "no pedestrians" reference: they remove the pedestrian delay, nothing more.
  Compare: junction box kept clear +8–11 points in every seed, clockwise loop 71→96 % (`whatif-v2.md`).
- South and north bridges do about the same; neither stands out.

The two mid-block crossings on Peace Ave (J05–J13) had no measurable effect (`footbridge-v2.md`).

![Sukhbaatar Square: people at street level vs footbridges (60 % cars, 600 people/h, seed 1)](results/media/square-footbridges.gif)

One seed (1) of the 60 % / 600 people/h case, 30 simulated minutes; render with
`python3 scripts/make_footbridge_gif.py 60 600 1 30`. At ~20 min the north side (Sambuu St) is jammed
today and flowing with bridges; the south side (Peace Ave at J13/J16) is jammed in both.

All bridges together, including round 1 (FB-W / FB-E mid-block on Peace Ave, their lights in bridge
mode as F4 in `footbridge-v2.md`), panes stacked, same case and seed:

![Peace Ave to Sukhbaatar Square: today vs all footbridges](results/media/all-footbridges.gif)

`ALL=1 python3 scripts/make_footbridge_gif.py 60 600 1 30`. The FB-W / FB-E lights carry no queue
either way; the north side clears with bridges; Peace Ave west of J13 stays jammed in both.

## Why this study adds pedestrians

The crossings here are at signalised corner junctions. People walk with the parallel green, and
turning cars must wait for them. Model v2 had no pedestrians, so it could not show that cost and a
bridge would always come out at zero. This study adds, around the square only:
- sidewalks on every road within 120 m of the four corner junctions; crossings guessed there by
  netconvert (31 crossings; only the 21 at the square carry walkers)
- people walking across each crossing both ways (`personFlow`), routed via the nearest sidewalks;
  two-stage crossings over Peace Ave at J13 (island in the middle) count as one crossing
- check (900 s test run): every one of the 21 crossings carried 138–149 walkers at 600/h

A footbridge = its crossings are removed (`<crossing discard="true">`), the signal programs are
rebuilt without their walk/clearance time, and their walkers leave the road. Signal programs are
rebuilt the same way (90 s cycle) in every network, so today and bridge nets are built alike.

| Set | Crossings removed |
|---|---|
| South | Peace Ave at J13 (both legs, two-stage) and J16 (both legs) + the lights beside them (OSM 1245746484, 8420678184, 14002450296): 9 crossing halves |
| North | Sambuu St at the NW corner (Sükhbaatar St) and NE corner (University St), both legs: 4 |
| Stay at grade | crossings over Sükhbaatar St, Chinggis Ave, University St, Olympic St: 8 |

## Results (mean of 3 seeds)

| Car demand | Scenario | Delay s/trip | Trips done | Gridlock teleports | Walk s (at-grade walkers) |
|---|---|---:|---:|---:|---:|
| 40 % | Q0 no pedestrians | 668 | 73 % | 748 | – |
| 40 % | Q1 today, 200 ped/h | 636 | 79 % | 620 | 71 |
| 40 % | Q2 south bridges, 200 | 651 | 73 % | 698 | 57 |
| 40 % | Q3 north bridges, 200 | 703 | 78 % | 656 | 81 |
| 40 % | Q4 both, 200 | 620 | 73 % | 658 | 49 |
| 40 % | Q1 today, 600 ped/h | 727 | 70 % | 835 | 142 |
| 40 % | Q2 south bridges, 600 | 703 | 71 % | 783 | 103 |
| 40 % | Q3 north bridges, 600 | 673 | 71 % | 775 | 103 |
| 40 % | Q4 both, 600 | 668 | 71 % | 760 | 71 |
| 60 % | Q0 no pedestrians | 746 | 54 % | 1,407 | – |
| 60 % | Q1 today, 200 ped/h | 733 | 54 % | 1,462 | 100 |
| 60 % | Q2 south bridges, 200 | 631 | 55 % | 1,267 | 88 |
| 60 % | Q3 north bridges, 200 | 612 | 58 % | 1,220 | 98 |
| 60 % | Q4 both, 200 | 663 | 58 % | 1,207 | 89 |
| **60 %** | **Q1 today, 600 ped/h** | 732 | **49 %** | **1,594** | 192 |
| **60 %** | **Q2 south bridges, 600** | 748 | **55 %** | **1,331** | 149 |
| **60 %** | **Q3 north bridges, 600** | 725 | **54 %** | **1,376** | 146 |
| **60 %** | **Q4 both, 600** | 708 | **55 %** | **1,321** | 82 |

0 collisions. "Walk s" is for the people still walking at street level (bridge users leave the
model), so it is not a comparison of walking times. Per-seed rows: `results/square-footbridges.csv`.

Per-seed ranges, 60 % / 600 ped/h: trips done today 47–51 %, south 53–56 %, north 50–57 %, both
53–56 %; gridlock today 1,438–1,730, both 1,306–1,350. Delay per trip overlaps (today 686–806 s,
both 623–769 s), because fewer trips finish when the net is jammed.

## Limits

- **Pedestrian volumes are assumed** (200 or 600 people/h per crossing). The result depends on them:
  no real counts yet. Counting people on the J13 and J16 crossings for 15 min at the peak would
  decide which row applies (add to the data-collection method).
- Cost to people not modelled: stairs (~6 m up and down), longer walks, people who keep crossing at
  grade under the bridge, ramps or lifts needed for wheelchairs and prams.
- Signal programs are netconvert's guesses, not the real ЗХУТ timings.
- Demand not calibrated; buses near-side, box not kept clear (as W0). Read as a comparison.

## Reproduce

```
python3 scripts/study_square_footbridges.py     # in the SUMO Docker image, ~48 min on 6 workers
SQFB_PEDS=1000 python3 scripts/study_square_footbridges.py   # another pedestrian level
```

3D: `city-3d/index.html`, layer "Proposed footbridges (what-if)", buttons S1–S4 (south), N1–N4 (north).
