# Solution map: the whole picture, not only junctions

Status: **working view, 2026-12-20.** Built on [01-understand/literature-review.md](01-understand/literature-review.md),
[01-understand/similar-cases.md](01-understand/similar-cases.md) and MOSS's own model runs.
Sources for every figure are in those two files. Items marked *(check)* are ideas not yet
verified for UB.

## 1. Why junction fixes alone cannot solve it

**Growth eats capacity.** Vehicles in UB grow about **+9.5 % a year**, roads about **+1.5 %**
(JICA 2022). A junction fix that adds 10 % capacity is used up by about one year of growth;
even the best package in our model (+25 points of trips completed) would be gone in 2–3 years.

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
| 1 | **Spread the peak** (same trips, other times) | Stagger school start times by district; staggered hours for government offices in the centre (the state sets its own staff's hours) | ~free, months | City official: schools 2nd biggest cause; September jams when schools open |
| 2 | **Avoid trips** | Government services online and in district centres; school places near home; some public-sector work from home | low, months–years | Monocentric city, called the biggest cause by a city official |
| 3 | **Run junctions properly** (MOSS Stage 2–3) | Yellow boxes kept clear by camera, bus stops past the junction, U-turn bans, no parking on arterials, signals set from real counts | low, months | Model: box +8–11 points; JICA 2022: U-turns, roadside parking |
| 4 | **Clear incidents fast** | Old cars (74 % over 10 years) break down in winter; minor crashes cleared from the lane quickly, not left waiting for police *(check current UB rules)* | low | Common practice elsewhere |
| 5 | **Make the bus faster than the car** | Peace Ave **already has a bus-only first lane**: make it work. Keep it continuous through junctions, keep cars and parked cars out (cameras), put stops where buses don't block the lane at junctions, give buses signal priority; route reform; school buses *(check existing programmes)* | low–medium, months | Seoul, Almaty worked; lanes in Tashkent, Tbilisi, Bishkek gained little where parking, gaps and weak enforcement broke them. UB's lane effect is not measured (literature review) |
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

What it says so far:
- **Enforcement first:** keeping cars out of the bus lane and out of junction boxes is the
  cheapest step and in this model helps cars too (−27 % delay).
- **Demand measures add the most on top** (trips done 69 % → 77–78 %, gridlock −29 % with
  20 % fewer cars).
- **Nothing alone clears the jam.** The model cannot yet reproduce the 2023 odd/even result;
  calibration is the next step before these numbers are used for decisions.

### Model gap: the bus lane (now modelled)

Peace Ave's first lane is bus-only all day, both directions, camera-enforced (reported by
Badral, 2026-12-20; OpenStreetMap tags it on only 17 segments). Earlier runs let cars use it;
[buslane-v2.md](03-solution-simulation/buslane-v2.md) adds it. Earlier junction and demand
runs did not have it, so compare within each study, not across them.

## 5. Where MOSS fits

MOSS does not build roads or set prices. It can:

1. **Compare options with evidence**, openly: junction fixes and demand measures in the same model.
2. **Add a simple city-level demand model** beside SUMO (see [ENGINEERING-PLAN.md](ENGINEERING-PLAN.md)):
   SUMO cannot test school times or parking prices city-wide.
3. **Measure before and after** when the city acts: yellow boxes, the 176 planned smart
   signals, another odd/even trial. A 2026 study names the lack of *"analysis of where and when
   traffic congestion occurs"* as a gap.
4. **Ask for data with public support behind it**: Traffic Control Centre congestion index,
   signal plans, bus GPS.
5. **Collect what people see every day**: photos, travel times, votes
   ([issues](https://github.com/badrallll/moss/issues)).
