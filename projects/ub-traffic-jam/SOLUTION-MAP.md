# Solution map: the whole picture, not only junctions

Status: **working view, 2026-12-20, corrected 2026-12-23** (growth figure, model results, levers 1, 3, 4 and 5).
Proposed focus for MOSS itself: one part of this map, **keep the bus moving on Peace Avenue** ([README](README.md)). Built on [01-understand/literature-review.md](01-understand/literature-review.md),
[01-understand/similar-cases.md](01-understand/similar-cases.md) and MOSS's own model runs.
Sources are linked here or in those two files. Items marked *(check)* are ideas not yet
verified for UB.

## 1. Why junction fixes alone cannot solve it

**Growth eats capacity.** Registered vehicles in UB grew **+6.1 % a year** from 2012 to 2025
([statistics office table](data/processed/ub-vehicles-nso.csv)); roads grow about **+1.5 %** (JICA 2022). At that pace a
junction fix that adds 10 % capacity is used up in less than two years. Growth stopped in 2025, after the city
limited new plates ([ikon](https://ikon.mn/n/3leb)); nobody knows yet if that will last. *(Corrected: this page used
JICA's +9.5 % before.)*

**Demand changes work far better than their size suggests.** Traffic near capacity is
nonlinear: once arrivals exceed what a road can serve, queues grow without limit. Take away a
little demand and delay falls a lot. UB's own 2023 odd/even trial shows it: **about 30 % fewer
cars took congestion from 86–92 % to 52 %.** Our model does **not** reproduce this yet (section 4): it
jams even at 42 % of demand, which tells us its capacity is too low and calibration comes first.

**So:** junction work buys capacity and time. A lasting solution also changes **how many cars
arrive, and when**, and gives people a real alternative to the car.

## 2. The levers

From cheapest and fastest to most expensive and slowest.

| # | Lever | Ideas for UB | Cost, time | Evidence |
|---|---|---|---|---|
| 1 | **Spread the peak** (same trips, other times) | Stagger school start times by district. State and city offices **already do it** since 20 April 2026: start 07:00–08:30, one day a week from home ([ikon](https://ikon.mn/n/3mur)); its effect on traffic has not been published | ~free, months | Mornings 19–39 % slower in term than in holidays ([Eagle](https://eagle.mn/r/121766)); a city official called schools the 2nd biggest cause |
| 2 | **Avoid trips** | Government services online and in district centres; school places near home; some public-sector work from home | low, months–years | Monocentric city, called the biggest cause by a city official |
| 3 | **Run junctions properly** (MOSS Stage 2–3) | Yellow boxes kept clear **by people or cameras** (paint alone does little), bus stops past the junction, U-turn bans, no parking on arterials, signals set from real counts | low, months | JICA 2022: U-turns, roadside parking. Paint alone: [no real effect](https://stride.ce.ufl.edu/wp-content/uploads/sites/153/2019/01/Saroj_Abhilasha_Poster.pdf). Staff on site in Seoul: crossing time 117 → 84 s ([Seoul Shinmun](https://go.seoul.co.kr/news/newsView.php?id=20100729012025)). Our model: helps, size to be re-run |
| 4 | **Clear incidents fast, and have a bad-day plan for buses** | Minor crashes moved off the lane quickly. The [rules](https://legalinfo.mn/mn/detail?lawId=208663) (3.5) already allow it when the car blocks others, once its place is marked in front of two witnesses, with photos if possible; drivers may not know this. For ice, crashes and closed roads: turn-back points and detours agreed beforehand, the bus lane kept open, riders told the same hour | low | 7 December 2026: ice and crashes, 8 km/h ([ikon](https://ikon.mn/n/3s8d)). 11 January 2025: 129 buses stood 2–6 hours ([ikon](https://ikon.mn/n/3bnl)). The city says it makes traffic plans for big events ([ikon](https://ikon.mn/n/3rq3)); we found no public plan for buses |
| 5 | **Make the bus faster than the car** | Peace Ave **already has a bus-only first lane**: make it work. Keep it continuous through junctions, keep cars and parked cars out (cameras), put stops where buses don't block the lane at junctions, give buses signal priority; route reform; school buses *(check existing programmes)* | low–medium, months | Seoul, Almaty worked; lanes in Tashkent, Tbilisi, Bishkek gained little where parking, gaps and weak enforcement broke them. UB: enforced since August 2025, official gains range from +2.7 % to about +50 %, no method published (literature review). High-capacity buses are promised on Peace Ave for 2027 ([ikon](https://ikon.mn/n/3riz)) |
| 6 | **Price** | First **parking prices in the centre** (easier, and frees lanes); later a congestion charge zone | medium, 1–3 years | Stockholm −20 %, NYC −11 % entries; UB's one-centre shape suits a zone |
| 7 | **Slow fleet growth** | Higher import tax on old cars; ownership costs | policy | 2024: +99k vehicles in one year |
| 8 | **Build missing links** | Railway crossings (only 6), east–west alternatives to Peace Ave | high, 5–10 years | JICA 2022, World Bank 2024; new roads fill up again without demand management |
| 9 | **Change where people live and work** | Sub-centres with jobs and services; ger-area redevelopment | very high, decades | Root cause |

## 3. Packages, not single measures

Every lever used alone has failed somewhere: Bogotá's plate limits led to second cars;
London's charge gains drifted back once road space was cut; bus lanes fail where cars park in
them. A workable package combines:

- **capacity** (lever 3) so the network works at all,
- **demand** (levers 1, 2, 6) so the gain is not eaten by growth,
- **an alternative** (lever 5) so people who leave the car have a way to travel.

Suggested order: levers 1, 3 and 4 now (cheap, no new law); 5 and parking prices next;
congestion charge and big building after the bus is good enough to be the alternative.

## 4. What our model says (Peace Ave corridor, v2)

> **Re-run before quoting (note added 2026-12-23).** These runs have two errors: bus stops shorter than the buses, and
> a bus lane cut at 10 places ([details](03-solution-simulation/chain-failure.md#two-errors-found-in-the-earlier-v2-bus-models)). The peak-spread row also ran for 120
> simulated minutes and the others for 90. "Trips done" counts vehicles, so a full bus counts the same as one car,
> and it is a share of each row's own demand. The table stays as a record.

Model comparison, not a forecast: demand is not calibrated yet. Details:
[junction what-ifs](03-solution-simulation/whatif-v2.md),
[demand what-ifs](03-solution-simulation/demand-v2.md),
[bus lane](03-solution-simulation/buslane-v2.md). 60 % demand, mean of 3 seeds:

| Package | Avg delay | Trips done | Gridlock |
|---|---|---|---|
| Cars use the bus lane, nothing done | 703 s | 53 % | 1362 |
| Bus lane kept clear (today) | 592 s | 56 % | 1121 |
| + yellow boxes kept clear | **515 s** | 69 % | 1040 |
| + peak spread 60→90 min | 636 s | 77 % | 1088 |
| + 20 % fewer cars | 549 s | **78 %** | **740** |

What it seemed to say, to be tested again:
- **Enforcement first:** keeping cars out of the bus lane and out of junction boxes is the
  cheapest step and in this model helps cars too.
- **Demand measures add the most on top**, but part of that comes from the longer run and from counting shares.
- **Nothing alone clears the jam.** The model cannot yet reproduce the 2023 odd/even result;
  calibration is the next step before these numbers are used for decisions.

### Model gap: the bus lane (now modelled)

Peace Ave's first lane is bus-only all day, both directions, camera-enforced (reported by
Badral, 2026-12-20; OpenStreetMap tags it on only 17 segments). Earlier runs let cars use it;
[buslane-v2.md](03-solution-simulation/buslane-v2.md) adds it. Earlier junction and demand
runs did not have it, so compare within each study, not across them.

## 5. Where MOSS fits

MOSS does not build roads or set prices. It can:

0. **Measure what people feel**: bus waits, gaps, people left behind and people per hour on Peace Avenue. We found
   only two open figures, both city claims without a method: 3–5 minutes on Peace Avenue in August 2025
   ([gogo](https://gogo.mn/r/0w1gkg)) and about 11 minutes on average in September 2026
   ([dorgio](https://dorgio.mn/p/162520)). So this comes first ([how](01-understand/README.md#how-to-count-buses-at-a-stop)).
1. **Compare options with evidence**, openly: junction fixes and demand measures in the same model.
2. **Add a simple city-level demand model** beside SUMO (see [ENGINEERING-PLAN.md](ENGINEERING-PLAN.md)):
   SUMO cannot test school times or parking prices city-wide.
3. **Measure before and after** when the city acts: new starting stops on route M:1 (tested from September 2026), yellow boxes, the
   upgrade of the city's 176 signals into one smart system, another odd/even trial. A 2026 study names the lack of *"analysis of where and when
   traffic congestion occurs"* as a gap.
4. **Ask for data with public support behind it**: Traffic Control Centre congestion index,
   signal plans, bus GPS.
5. **Collect what people see every day**: photos, travel times, votes
   ([issues](https://github.com/badrallll/moss/issues)).
