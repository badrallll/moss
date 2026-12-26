# 001 — UB traffic jam problem

**Status:** Stage 1 — Understand · started 2026-12-08 · new focus proposed 2026-12-23

## The main problem

**Too many car trips go to one small centre at the same hours. Bus riders pay the most: they wait
outside in the cold for buses that come late and full.**

![Nearly half of bus users say their bus comes every 25 minutes or more](data/processed/ub-bus-frequency-survey.png)

- **One small centre.** About 828,000 trips a day end inside the inner ring (Ikh Toiruu). That is 29 % of all
  trips in the city, and only about 64,000 people live there. In the whole city 64 % of trips are by car and
  24 % by bus. (Survey of 15,000 households, 2022, [city study][legal23].)
- **Long rides.** 47 % of bus users ride for an hour or more on a typical trip ([World Bank 2024][wb24ped], PDF page 91).
- **Full buses.** Riders complain first that the bus is always full (68 %). Next come an uncomfortable ride
  (64 %), hard waits in winter (54 %) and long waits (50 %) ([JICA 2022][jica22], page 3-68).
- **Cold.** At 08:00 on working days the city weather station reads −25 °C or colder on about 15 days
  a winter ([our count](03-solution-simulation/chain-failure.md#does-this-really-happen)).

## Proposed focus

> **Proposed, not decided yet** (2026-12-23). Tell us if you disagree.

**Keep the bus moving on Peace Avenue, on ordinary days and on bad days, so people wait less in the cold.**

This is one part of the main problem. We chose it because a small open project can measure it, and the
city can act on it quickly. It does not remove the first cause: fewer car trips need city policy
(see the [solution map](SOLUTION-MAP.md)).

A **bad day** is ice, a crash or a closed road. On 7 December 2026 ice and crashes cut the city's average
speed to 8 km/h, from 10–12 on other days ([ikon](https://ikon.mn/n/3s8d)). On 11 January 2025 a rally at
the square left 129 buses standing for 2–6 hours ([ikon](https://ikon.mn/n/3bnl)).

**Why now:**
- The city has published two waiting times, both without a method. In August 2025, once the first lane was cleared for
  buses and before school started: 3–5 minutes on Peace Avenue, down from 8–10 ([gogo](https://gogo.mn/r/0w1gkg)). In
  September 2026: about 11 minutes on average ([dorgio](https://dorgio.mn/p/162520)). In 2026 riders
  ([ikon](https://ikon.mn/n/3m3v)) and the City Council's own group ([ikon](https://ikon.mn/n/3s69)) still report long waits.
  We found no independent check. MOSS can be that check.
- In November 2026 the city named Peace Avenue as one of three routes for high-capacity buses in 2027
  ([ikon](https://ikon.mn/n/3riz)). We found no budget or design for it yet. Honest "before" numbers are worth most now.

**How we will know it works.** We count people, not vehicles, because a full bus is not the same as one car:

| We measure | Why | Measured by MOSS so far |
|---|---|---|
| Average wait at the stop, in minutes | This is what people feel | nothing yet |
| How even the gaps between buses are | Three buses together, then none, means a long wait | nothing yet |
| People left behind because the bus is full | The riders' first complaint | nothing yet |
| People per hour through a lane or junction | Counting vehicles hides the bus | nothing yet |

## What causes the jam

| # | Cause | Best evidence | How sure |
|---|---|---|---|
| 1 | Too many car trips to one centre at the same hours | Two trials with odd/even number plates. 2022, one Monday against 2021: 46 % fewer vehicles, 7–8 → 17–18 km/h ([shuud](https://www.shuud.mn/a/542815)). 2023: 30 % fewer cars, jam level 86–92 → 52 % ([ubn](https://ubn.mn/p/49365)) | strong |
| 2 | The school run (part of 1) | Mornings 19–39 % slower in term than in holidays ([Eagle](https://eagle.mn/r/121766)) | medium to strong |
| 3 | Badly run junctions: blocked boxes, signals worked by hand | Seen everywhere, but we found no count of its share of the delay | medium |
| 4 | Missing links, weak buses, parking, winter, crashes | Real, but thinly measured | weak to medium |

The order is our judgement. We found no study that splits UB's total delay by cause.

## What we know so far

**MOSS has not measured anything on the street yet.** The results below come from a traffic model with
assumed traffic. They help us choose what to measure. They are not a forecast.

- **A blocked square hurts for a long time.** Twenty minutes blocked makes the average bus wait three
  times longer (1.2 → 3.6 min), and the worst moment comes 23 minutes *after* the road opens again.
  With the bus lane kept open the wait is 1.5 min. → [chain-failure.md](03-solution-simulation/chain-failure.md)
- **A bus lane looks bad if you count vehicles and good if you count people:** 2 % fewer vehicles, but
  about 10 % more people. An older run, to be repeated. → [lanes-islands.md](03-solution-simulation/lanes-islands.md)
- **Most older simulations must be run again before anyone quotes them.** → [which ones and why](03-solution-simulation/README.md)

## Next steps

| When | What | Why |
|---|---|---|
| Late (planned for 25 December 2026) | Ask the bus department (НТБГ) and Ulaanbaatar Smart Card for the GPS times of route M:1 buses from 1 November 2026 until now. Ask also: from which day do some M:1 buses start from stops along the way? Which tracking system does each record come from? How were the "3–5 minutes" measured? | M:1 is the most used route. The new starting stops were tested from September ([dorgio](https://dorgio.mn/p/162520)) and reported again on 9 December ([ikon](https://ikon.mn/n/3s74)). The old tracking system was due to stop on 1 December ([ikon](https://ikon.mn/n/3rn0)). Without the exact days, a before-and-after comparison can mislead |
| By 30 December 2026 | Ask the city's World Bank transport project: will the new smart signals let buses go first, and is Peace Avenue included? | The design is due for approval that day ([World Bank](https://documents.worldbank.org/curated/en/099111826220011861/pdf/P174007-a768afb3-39e4-46f9-aeda-832660c431b5.pdf), page 13) |
| Before 18 January 2027 | One trial count of about 20 buses at the Central Post Office stop, westbound, about 17:00 | Riders say M:1, Ch:57 and Ch:58 are late and full on Peace Avenue then ([ikon](https://ikon.mn/n/3m3v)). GPS cannot show the people left behind; a person can |
| Same visit | Look: can buses go straight on from the bus lane at the square's two southern corners (J13, J16)? | The model depends on it |
| About 30 December, or by 14 January 2027 if they extend it | The Traffic Control Centre's answer is due ([asked 22 December](01-understand/requests.md)) | Signal timings, counts, speeds |
| If the city gives no bus data | Count about 80 gaps before 18 January and 80 after | 20 gaps are too few to compare: see [how to count](01-understand/README.md#how-to-count-buses-at-a-stop) |
| By 31 January 2027 | Write a one-page **bad-day plan** for buses: where they turn back, which lane stays open, who keeps it open, how riders are told | The city's winter headquarters works until 15 March ([ikon](https://ikon.mn/n/3s85)) |
| February 2027 | Ask for the January bus data | School lessons restart on 18 January ([ikon](https://ikon.mn/n/3s5h)): a clear before and after |
| After that | Run the old studies again, compare them with the counts, then make **one** request to the city, with a before-and-after plan | Small projects that changed something had one clear number and one clear request |

## Stages

MOSS closes a stage only when its exit criteria are met. Here Stages 2 and 3 started before Stage 1 was
finished, so their results are drafts. None of the exit criteria is met in full yet.

| Stage | Question | On 2026-12-23 |
|---|---|---|
| [1. Understand](01-understand/) | Is the problem real, how big is it, who is hurt? | Desk research done. No street data |
| [2. Research](02-research/) | Why does it happen at each place? | 16 of 19 places looked at from satellite pictures. No field visit |
| [3. Solve and simulate](03-solution-simulation/) | What change helps, and by how much? | Many model runs. The model is not calibrated |

How each stage is done, and when it is good enough: [ENGINEERING-PLAN.md](ENGINEERING-PLAN.md).

## Read more

- **[See every simulation in your browser](https://badrallll.github.io/moss/sim/)**: the 3D models, the answers and how far to trust each one
- [Traffic counter plan](counter/): how volunteers can count, starting by hand
- [A safer counter network](counter/network.md): only numbers leave the device, with a 1-minute video
- [Full report: the main problem and our focus](reports/UB%20traffic%20main%20problem%20and%20focus.md) (2026-12-23), with its [research notes](research_notes/UB%20traffic%20main%20problem%20and%20focus/)
- [Solution map](SOLUTION-MAP.md): everything the city could do, not only junctions
- [Data and its sources](data/README.md) · [scripts](scripts/) · [history of UB traffic](01-understand/history.md)

## Maps

**Candidate hotspots.** Places named in studies and city plans. MOSS has not measured any of them, and
the points for J02 and J12 are in the wrong place.

![Candidate hotspots](data/processed/ub-hotspots.png)

**Road network** (2026-12-08), from OpenStreetMap: 53,551 road segments, 21,560 junctions, 91 of them with
signals. OSM is missing many of UB's traffic lights and has no real signal timings yet, see
[data gaps](data/README.md#known-gaps). Rebuild: `scripts/fetch_ub_osm.py` → `scripts/build_sumo_net.sh` →
`scripts/plot_net.py`.

![UB road network](data/processed/ub-network.png)

[legal23]: https://legalinfo.mn/storage/uploads/process/202311/file_1698831459403624_160820225138612.pdf
[wb24ped]: https://documents1.worldbank.org/curated/en/099121824023181266/pdf/P1781721b1f8fb07f1ad8c1f9ac976fabf2.pdf
[jica22]: https://openjicareport.jica.go.jp/pdf/12367587.pdf
