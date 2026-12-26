# Fewer lanes, pedestrian islands, hard bus lane at J13/J16 (2026-12-22)

> **Re-run before quoting (note added 2026-12-23).** B0 used 10 m bus stops for 12 m buses, and the
> bus lane was cut at 10 places, including J13 and J16 ([details](chain-failure.md#two-errors-found-in-the-earlier-v2-bus-models)).
> Counted in people, the bus lane (C1) looks better than in this table: about 10 % more people get
> through than in B1, although 2 % fewer vehicles do. This uses a 2011 street count of people per
> vehicle; rebuild with `scripts/recount_people.py`.

**Prompt:** a comment on the Facebook group post: the J13 crossroads is too big for one yellow
box; reduce the lanes first, add islands between the lanes for pedestrians, make hard-wall bus
lanes. Tested on top of the system package (`system-package.md`, B1), 60 % car demand,
600 people/h per crossing round Sukhbaatar Square, seeds 1-3.
Script: `scripts/study_lanes_islands.py`, data: `results/lanes-islands.csv`.

| Scenario | Delay s/trip | Trips done | Gridlock | J13 veh/h | J16 veh/h |
|---|---:|---:|---:|---:|---:|
| B0 today | 732 | 49 % (47–51) | 1,594 | 501 | 588 |
| B1 system package (footbridges) | 614 | 75 % (73–78) | 1,062 | 894 | 940 |
| C1 B1 + hard bus lane | 572 | 73 % (70–77) | 1,005 | 701 | 726 |
| C2 C1 + smaller J13/J16 | 522 | 67 % (66–67) | 1,157 | 665 | 533 |
| C2g C2, crossings at grade, no islands | 588 | 65 % (64–67) | 1,202 | 530 | 441 |
| C3 C2g + pedestrian islands | 506 | 69 % (68–70) | 1,083 | 633 | 526 |
| C4 C3 + 30 % fewer cars | 454 | 84 % (83–85) | 542 | 640 | 560 |
| B3 B1 + 30 % fewer cars (reference) | 451 | 91 % (89–93) | 452 | 808 | 912 |

Buses (120 per hour, both ways; seeds 1-3, re-run with trip logs):

| | Buses through in the run | of 120 |
|---|---:|---:|
| B1 no bus lane | 66 (51–85) | 55 % |
| **C1 hard bus lane** | **101 (90–117)** | **84 %** |
| C2 bus lane + smaller junctions | 78 (77–79) | 65 % |

![J13/J16: package, + hard bus lane, + fewer lanes (60 % demand, seed 1)](results/media/lanes-islands.gif)

`python3 scripts/make_lanes_gif.py 60 600 1 30`. One seed; at 20 min the bus-lane pane has cars
moving on Peace Ave eastbound and Chinggis Ave while today's package pane is fully stopped; with
fewer lanes the queues into J16 from the north and east grow. Islands are not drawn (approximation).

## What it shows

1. **Hard bus lane: yes.** 53 % more buses get through (66 -> 101 of 120) and car delay falls
   7 %; trips done for cars stay within noise (73 % vs 75 %). Same direction as `buslane-v2.md`.
   Each bus carries ~50-80 people, so this is the biggest gain for people, not shown in car stats.
2. **Fewer lanes at J13/J16: not in this model.** Cutting the 4-5 lane flares back by one lane
   (junctions ~16 % smaller: J13 1,790 -> 1,500 m², J16 2,041 -> 1,737 m²) lowers delay per
   finished trip, but fewer trips finish (73 -> 67 %) and J16 passes 27 % fewer vehicles. Even
   buses do worse than with the bus lane alone. Lower delay here is survivor bias: fewer cars get
   through, the rest wait outside.
   SUMO counts the lost lane but not all the gains (less fighting for position, shorter
   clearance a real engineer would re-time), so this is pessimistic; but nothing here says a
   smaller junction pays off while the corridor is over capacity.
3. **Pedestrian islands: yes, about as good as footbridges.** At grade without islands 65 %,
   with islands 69 %, with footbridges 67 %. Islands are far cheaper than bridges and keep
   people at street level. (Approximation: walkers block each car stream half as long; see below.)
4. **Fewer cars still decide it.** C4 (84 %) is below B3 (91 %) because of the smaller
   junctions; the best combination is B1 + bus lane + islands, keeping the lanes, + fewer cars.

**Reply in one line:** hard bus lane and islands, yes; fewer lanes, no; instead an officer (or exit detectors) who
cuts wasted greens at J13/J16, which beats fewer lanes clearly (81 % vs 67 %).

## Instead of fewer lanes: signals that work like a traffic officer (C5-C8)

Badral's alternative to shrinking: keep the lanes and run J13/J16 the way a police officer
unblocks a junction by hand. Script `scripts/study_police.py` (TraCI controller on C1, every 1 s).

| Scenario | Delay s/trip | Trips done | Gridlock | J13 veh/h | J16 veh/h |
|---|---:|---:|---:|---:|---:|
| C1 package + bus lane (fixed plans) | 572 | 73 % (70–77) | 1,005 | 701 | 726 |
| C2 C1 + fewer lanes | 522 | 67 % (66–67) | 1,157 | 665 | 533 |
| C5 "max-pressure" officer at J13/J16 | 595 | 67 % (66–69) | 1,224 | 619 | 499 |
| C6 max-pressure at every signal | 686 | 57 % (56–58) | 1,582 | 630 | 456 |
| **C7 officer skips wasted greens, J13/J16** | **567** | **81 % (79–85)** | **784** | **889** | **953** |
| C8 same rule at every signal | 564 | 79 % (78–81) | 855 | 762 | 756 |

![J13/J16: fixed plans vs officer who cuts wasted greens (60 % demand, seed 1)](results/media/officer.gif)

`python3 scripts/make_police_gif.py 60 600 1 30`. One seed; at 20 min 290 vehicles in view, 88 %
stopped, vs 78, 65 % stopped. The table (3 seeds) is the measure, not this picture.

- **What works (C7):** keep the normal plan and its timing (so the green wave stays), and cut a
  green short only when it is wasted: nobody on it can move (exit blocked or no queue) while
  another direction is waiting. Trips done 73 -> 81 %, gridlock −22 %, J13 and J16 each pass
  ~30 % more vehicles. Only at the two corners; adding it everywhere (C8) is no better.
- **What does not (C5/C6):** "always give green to the biggest queue" (max-pressure) breaks the
  green wave and loses a yellow on every switch; everywhere it drops to 57 %.
- So the officer's job is mostly **not wasting green on a blocked exit**, not chasing queues.
  In real life: a skilled officer at J13/J16 in the peak, or detectors (cameras/loops) on the
  exits feeding the same rule into the signal controller.
- Check: the controller with skipping switched off (seed 1) gave 75 % vs 72 % for C1's fixed
  plans, so up to ~3 points of C7's gain may be the controller itself, not the rule.
- A first run read the wrong signal program and restarted every signal at stage 0 (no green
  wave); it made every officer variant look worse and was thrown away.

## Method notes

- Bus lane: Peace Ave kerb lane bus-only both ways (`study_buslane_v2.tag_bus_lanes`, 68 ways,
  82 lanes), `--osm.lane-access`; cars can never enter it. Right turns cross its end at junctions.
- Smaller junctions: every car edge within 45 m of J13/J16, under 100 m long, with 3+ car lanes
  loses its leftmost lane (12 edges). Built by a plain-XML round trip keeping each edge's
  original turns; a first try lost Sükhbaatar St's left turn (a hidden turn ban that gave a false
  87 %) and was thrown away.
- Islands: SUMO's guessed crossing spans the whole road; with an island a walker is in each car
  stream's path for half the crossing time, so walker speed is doubled (1.39 -> 2.8 m/s). Walkers
  exist only round the square. Read C3 as an upper bound.
- Signals in every C scenario: re-timed (Webster) + green wave + J13 plan, as in B1.
- Bus counts are buses that finished their trip within the 90-minute run.

## Limits
Signal plans are SUMO's, not ЗХУТ's (letter sent 2026-12-22); demand not calibrated; pedestrian
volume assumed. A comparison between options, not a forecast.
