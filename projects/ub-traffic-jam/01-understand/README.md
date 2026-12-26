# Stage 1 — Understand the problem

> **Changed 2026-12-23 (proposed).** This stage used to ask only about vehicles. It now asks about people
> first. New lines are marked **(new)**. The four older exit criteria are kept.

## Questions

**People**
1. Who waits, how long, and how cold is it? **(new)**
2. How even are the gaps between buses? **(new)**
3. How many people are left behind because the bus is full? **(new)**
4. How many people per hour pass by bus, by car and on foot? **(new)**
5. What happens to buses on a bad day (ice, crash, closed road), and how often is there one? **(new)**

**Traffic**

6. Where does traffic jam? (road sections, junctions, traffic lights)
7. When? (hour of day, weekday vs weekend, season, school term, plate-restriction day)
8. How bad? (speed vs free-flow speed, delay, queue length)
9. Is it getting worse year to year?

What desk research already answers: [literature-review.md](literature-review.md), [hypotheses.md](hypotheses.md)
and the [December 2026 report](../reports/UB%20traffic%20main%20problem%20and%20focus.md).

## Method

1. **Ask for bus data. (new)** Bus GPS times from the bus department (НТБГ) and Ulaanbaatar Smart Card. Researchers
   at the Mongolian University of Science and Technology got one month of it for a
   [2025 paper](https://www.mdpi.com/2079-9292/14/8/1693), so it can be done. Ask which tracking system the
   records come from: the old one was due to stop on 1 December 2026 ([ikon](https://ikon.mn/n/3rn0)). By [law][openlaw] (15.6, 15.7) the answer is
   due in 5 working days, or up to 10 more if the office extends it.
2. **Count buses and people at one stop. (new)** See below.
3. **Travel times:** the same routes at the same hours (07–10, 12–14, 17–20) for at least 2 weeks. Best sources: our own
   GPS drives and bus GPS. Google's [terms](https://cloud.google.com/maps-platform/terms) (3.2.3) do not let customers store or republish
   its map data, so check the terms of any map service before saving its times.
4. **Field checks:** short counts at a few suspected hotspots (vehicles by type per 15 min, queue length,
   signal cycle with a stopwatch).
5. **Official sources:** signal timing plans, traffic counts, registrations. Every request goes in [requests.md](requests.md).
6. **Rank hotspots** by the delay of *people* (delay × people), next to delay × vehicles → `hotspots-ranked.csv`.

### How to count buses at a stop

One person with a phone is enough to start. For every bus, write:

| Time (h:mm:ss) | Route | How full (seats free / standing / packed) | People left behind |
|---|---|---|---|
| 17:02:10 | M:1 | packed | 6 |

*(The row is an example, not data.)*

- **Average wait** = (sum of each gap × itself) ÷ (2 × sum of the gaps), for one route and one direction.
  Gaps of 10, 10 and 10 minutes give 5 minutes. Gaps of 5, 5 and 20 give 7.5: the same number of buses, but a longer wait.
- **How many buses:** about 20 gaps show whether the method works, but the result can be wrong by 30–45 %. About 80 gaps for one
  route and direction bring that to about 15–25 % (our own calculation, for uneven gaps).
- **First place and time:** Central Post Office stop, westbound, about 16:30–18:30, routes M:1, Ch:57 and Ch:58.
- **Stay safe:** at −25 °C count in short turns or from a warm place with a view of the stop. No faces or number plates in photos.

## Deliverable

- `problem-report.md`: maps and charts of who waits, where, when and how long
- `hotspots-ranked.csv`: top hotspots for Stage 2
- Go / no-go decision for Stage 2

## Exit criteria

- [ ] Average wait, gaps and people left behind measured at one Peace Avenue stop or more, with about 80 gaps per route and direction **(new)**
- [ ] People per hour, by bus and by car, counted at one place or more **(new)**
- [ ] Road network + signals mapped
- [ ] ≥ 2 weeks of travel-time data on fixed routes
- [ ] Top 20 hotspots ranked with measured delay
- [ ] Hypotheses (see [hypotheses.md](hypotheses.md)) marked supported / not supported

**On 2026-12-23** none is met in full. The road network is mapped, but many signals are missing from OpenStreetMap.
The hypotheses are marked from other people's studies, not from our own data.

[openlaw]: https://legalinfo.mn/mn/detail?lawId=16390263044601
