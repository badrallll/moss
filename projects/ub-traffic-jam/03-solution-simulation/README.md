# Stage 3 — Solution and simulation

> **Read this first (2026-12-23).** The model is not calibrated: its traffic is assumed, not counted. The studies can compare
> options with each other. They cannot say what will happen on the street. This stage also started before Stage 1
> was finished, so every result here is a draft that helps us choose what to measure ([stages](../README.md#stages)).

**[Open every simulation in your browser](https://badrallll.github.io/moss/sim/)**: no install needed.

## Studies

### Current: known errors fixed, still not calibrated

| Study | Question | Answer in the model |
|---|---|---|
| **[Central Post Office junction in 3D](post-office-3d/)** (2026-12-23, corrected 2026-12-25) | One real junction (J13) with solid cars: which of 25 fixes helps most? | Five cheap fixes together: about a quarter less lost time on an ordinary day, and about two thirds less after a crash, if drivers keep the middle clear. Closing the left turn from the east: more than half less, but 900 cars an hour must use other streets |
| **[The other three corners of the square in 3D](post-office-3d/#the-other-three-corners)** (2026-12-25) | The same test at J16, J17 and J18. Their traffic is our estimate: no counts exist | Cheap fixes: a quarter to almost half less lost time. Closing some left turns as well: 58 to 67 % less, but 245 to 560 cars an hour must use other streets |
| **[Chain failure](chain-failure.md)** (2026-12-23) | The square is blocked for 20 minutes. What happens to the buses, and what helps? | The average bus wait triples (1.2 → 3.6 min). The worst moment comes 23 minutes after the road opens again. With the bus lane kept open: 1.5 min |

### Run again before quoting

These use bus stops that are shorter than the buses. Runs with a bus lane also have it cut at 10 places
([details](chain-failure.md#two-errors-found-in-the-earlier-v2-bus-models)). So we list only the direction of each answer, not its size.

| Study | Question | What it seemed to say |
|---|---|---|
| [Hard bus lane, fewer lanes, islands, "officer" signals](lanes-islands.md) (2026-12-22) | Do hard bus lanes or smaller junctions help at J13 and J16? | The bus lane: yes, many more buses get through. Fewer lanes: no. Cutting wasted green time: yes |
| [System package](system-package.md) (2026-12-22) | What fixes the whole corridor, not one junction? | The same rules at every junction **and** fewer cars. Neither works alone |
| [J13 and J16 package](sw-se-package.md) (2026-12-22) | Why do the square's southern corners stay jammed? | They block each other. Boxes kept clear help most. The one-way loop makes it worse |
| [Footbridges at the square](square-footbridges.md) (2026-12-22) | Do footbridges help traffic? | Only when very many people cross |
| [Footbridges on Peace Avenue](footbridge-v2.md) (2026-12-22) | Would two footbridges between J05 and J13 help traffic? | No effect we could see |
| [Bus lane](buslane-v2.md) (2026-12-20) | Does a clear bus lane slow the cars? | No |
| [Demand](demand-v2.md) (2026-12-20) | Fewer cars, a longer peak, or better junctions? | All help a little, together more. The longer-peak runs also lasted longer, so that part is unproven |
| [What-if](whatif-v2.md) (2026-12-20) | Boxes, bus stops, signals, one-way loop? | Boxes kept clear are the most reliable single fix. Its good result for the loop was reversed later |

### Superseded: the first model (v1)

| Study | Why it is not used |
|---|---|
| [Sukhbaatar Square ring](sukhbaatar-square-solution.md) (2026-12-08) | Its "up to 64 % less delay" was one run at the lowest traffic level |
| [Peace Ave corridor](peace-ave-corridor.md) (2026-12-08) | Its winner, the one-way loop, made things worse once people on foot were added (72 → 66 % of trips done) |

<details>
<summary>Old pictures from the first model</summary>

Peace Avenue, today (top) and with the one-way loop (bottom):

![Peace Ave corridor: today vs clockwise loop](results/media/corridor-today-vs-loop.gif)

Sukhbaatar Square, today and with the loop:

![Sukhbaatar Square: today vs clockwise loop](results/media/square-today-vs-loop.gif)

| Corridor scenarios | Square scenarios | Square geometry options |
|---|---|---|
| ![Corridor results](results/peace-ave-corridor.png) | ![Square results](results/sukhbaatar-square.png) | ![Geometry results](results/sukhbaatar-square-geometry.png) |

</details>

### Model checks and 3D views

- **[Calibration log](peace-ave-calibration.md)** (2026-12-11 to 12-18): the model against travel times on Peace Avenue. A faster driver
  reaction seemed to free the jams, but those cars were colliding. With that fixed, both models still lock up at full
  demand, and the demand must be fitted again.
- **[Calibration papers](calibration-literature.md)**: what others do, and the targets.
- **[Square in 3D](square-3d/)** and **[junction without signals](no-signal-junction/)**: animations, not evidence.
- **[3D city model](city-3d/)** (2026-12-14): low-poly 3D Ulaanbaatar from OSM: 244,163 buildings,
  24,669 roads, the 19 hotspots. Each building is screened: 187 stand in the strip a main road would need
  for +1 lane each way + sidewalk within 500 m of a hotspot; 368 schools/hospitals/markets/malls feed
  traffic near hotspots. Heights are real for only 3,783 buildings (1.5 %); the rest are estimated.
  Build: `uv run --with osmium scripts/fetch_ub_buildings.py` → `python3 scripts/build_city_3d.py`;
  view online: [https://badrallll.github.io/moss/sim/view.html?s=city](https://badrallll.github.io/moss/sim/view.html?s=city), or locally: `cd 03-solution-simulation/city-3d && python3 -m http.server 8765`, open http://127.0.0.1:8765.

## What every new study must report

People first, then vehicles:

1. **Average and longest bus wait** at the stops, in minutes.
2. **Buses that got through**, out of all that started.
3. **People that got through:** buses × 39.5 + cars × 1.83, from a street count in November 2011
   ([JICA 2013](https://openjicareport.jica.go.jp/pdf/12119830_01.pdf)). Replace these with our own count when we have one.
4. Vehicles, delay and gridlock, as before. Say how many seeds, and give the range.

Example of why this matters: a hard bus lane lets 2 % fewer *vehicles* through but about 10 % more *people*
(`scripts/recount_people.py` → [people-recount.csv](results/people-recount.csv); an older run, to be repeated).

## Publish the 3D pages

`python3 scripts/publish_sims.py` copies the 3D pages and their data into `docs/sim/`, which GitHub Pages serves.
Run it after changing one of them. It stops if the data has not been built.

## Tools (all open source)
- **OpenStreetMap** — road network, signals
- **SUMO** (Eclipse SUMO, https://eclipse.dev/sumo/) — traffic simulation
  — no install needed: scripts use the official Docker image
  `ghcr.io/eclipse-sumo/sumo` when SUMO isn't on PATH
- **Python** — data prep and result charts

## Pipeline
1. `scripts/fetch_ub_osm.py` → `data/raw/ub.osm` (roads + signals)
2. `scripts/build_sumo_net.sh` → `output/ub.net.xml` (SUMO network, ~176 MB, not in git)
   ✅ built 2026-12-08: 53,551 edges, 21,560 junctions, 91 signalised (default 90 s cycles)
   — map: `scripts/plot_net.py` → `data/processed/ub-network.png`
3. Demand: build routes from Stage 1/2 counts (`routeSampler.py` / `flowrouter.py`)
4. **Calibrate:** tune until simulated travel times, bus waits and queues match measured
   ones within ~15 % — method and papers: [calibration-literature.md](calibration-literature.md)
5. **Scenarios:** one folder per fix in `scenarios/<name>/`, each a diff on the base
   network or signal plan
6. **Compare:** the list above
7. **Map:** jam map of UB — base vs each scenario

## Fix types to test
Bus lane kept open through junctions, a bus plan for bad days, junction boxes kept clear, signal
retiming / coordination (green wave), adaptive signals, turn bans, lane re-marking, removing parking at
hotspots, junction redesign.

## Exit criteria
- [ ] Base model calibrated
- [ ] Each candidate fix simulated and ranked by benefit **to people**, not only to vehicles
- [ ] Public report + map
