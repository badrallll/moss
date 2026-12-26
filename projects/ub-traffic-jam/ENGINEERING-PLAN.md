# Engineering plan

How this project is run as a traffic-engineering study, not just a simulation.
Agreed 2026-12-14, saved 2026-12-18. The stage plan is in the [README](README.md);
this file says how each stage is done and when it is good enough.

> **Proposed 2026-12-23, not agreed yet.** People first, and measure before more simulation:
> 1. **Order of work:** real bus data and counts → fit the model → compare options. The guidelines below say the same:
>    "The alternatives analysis cannot be started until the calibrated model has been reviewed and accepted"
>    ([FHWA 2019](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter1.htm)). Until then a model run is a draft that helps choose what to measure.
> 2. **Every result is given in people too:** average bus wait, gaps between buses, people left behind, people per hour.
>    Counts of vehicles stay as a second line.
> 3. **New end product:** see the last section.
>
> Lines added for this are marked **(new)**.

## Methods it follows
- **FHWA Traffic Analysis Toolbox, Vol. III** (microsimulation guidelines): the 7-step process below. The GEH and 15 %
  targets come from its [2004 edition](https://ops.fhwa.dot.gov/trafficanalysistools/tat_vol3/sect5.htm); the 2019 edition tests against how much real days vary.
- **HCM level of service (LOS)**: a common A–F scale for junction and corridor delay, so results can be compared with other cities.
- **Avoid – Shift – Improve**: options are tested in that order: fewer/shorter trips, then other modes (bus, walking), then road and signal changes.

## The 7-step microsimulation process
1. **Scope**: Peace Ave corridor first, from West 4-way (J05) to East 4-way (J01), then Sukhbaatar Square (J16).
2. **Data collection**: see "Ground truth" below.
3. **Base model**: OSM → SUMO network ([data/README.md](data/README.md)).
4. **Error checking**: fix the network before any calibration (see "Now").
5. **Calibration**: driver behaviour first, then demand ([peace-ave-calibration.md](03-solution-simulation/peace-ave-calibration.md)).
6. **Alternatives**: test Avoid / Shift / Improve options on the calibrated model.
7. **Report**: before/after results and a pilot proposal.

## Targets (calibration is done when)
- **GEH < 5** for at least 85 % of counted links/turns (GEH compares simulated and counted hourly flows).
- **Travel time within 15 %** of observed on each measured corridor section.
- **Queues in the right place**: congestion starts at the same junctions as in the observed data.
- **Validation on held-out data**: one weekday not used for calibration must also meet the targets.
- Results are means over enough seeds to give a stable answer (seed spread is reported, not hidden).
- **Bus waits (new):** the average wait in the model is within 15 % of the wait counted at the same stop and hour.

## Ground truth needed (the biggest gap)
- **Bus GPS times for route M:1 (new)** from 1 November 2026, then January 2027, from НТБГ and Ulaanbaatar Smart Card.
  Ask for one tracking system for the whole period (the old one was due to stop on 1 December, [ikon](https://ikon.mn/n/3rn0)),
  and for the day M:1 buses began to start from other stops.
- **Bus counts at one stop (new):** gaps, how full, people left behind ([how](01-understand/README.md#how-to-count-buses-at-a-stop)).
- **People per hour (new):** buses and cars by lane at one place, with the people inside a sample of them. The only
  figures we have are from November 2011 (1.83 per car, 39.5 per large bus, [JICA 2013](https://openjicareport.jica.go.jp/pdf/12119830_01.pdf)).
- **Stage 1 exit**: 2 weeks of travel times on the corridor, and a ranked top-20 hotspot list.
- **Video turning counts** at J05, J13, J16 and J01 (morning and evening peak, 15-minute bins).
- **Signal timings** by stopwatch (cycle, greens, phases), and when police control junctions by hand.
- **Own GPS runs** along Peace Ave, both directions.
- **One held-out weekday** for validation.
- Ask UB Traffic Control Center (UBTCC) for signal plans and detector counts before collecting by hand.

## Now: error checking on Peace Ave (before more calibration)
- ~~Add the traffic lights missing from OSM between J05 and J13 (why the west half never congests).~~ Done 2026-12-18.
- ~~Extend the model area west; it ends only ~300 m west of J05, so through traffic from the west is missing.~~ Done 2026-12-18.
- ~~Fix lane-to-turn mapping at J16 (SE corner of Sukhbaatar Square).~~ Done 2026-12-18 ([log](03-solution-simulation/peace-ave-calibration.md)).
- Bus stops long enough for the buses, and a bus lane without cuts, in **every** study script (so far only in
  `study_chain_failure.py`). **(new)**
- Then refit demand with a 0.5 s step. (The earlier setting, tau 0.9 s with a 1 s step, made cars collide.)

## Beyond SUMO
- Add a city-level demand model next to the SUMO corridor models, so Avoid and Shift options
  (trip changes, mode shift) can be tested, not only road changes.

## End product
- Agreed 2026-12-14: a pilot proposal: **box-junction enforcement at Sukhbaatar Square** (cars may not enter the
  junction unless they can leave it), with a before/after measurement plan.
- Proposed 2026-12-23 **(new)**: **"Keep the bus moving through the square"**, one pilot with a before/after count of
  bus waits. It has two parts:
  1. *Every day:* bus lane and junction boxes kept clear at J13 and J16 by people or cameras. Traffic Rule 15.2 already
     bans entering a junction you cannot leave.
  2. *Bad days (ice, crash, closed road):* a one-page bus plan agreed beforehand, with turn-back points, who keeps the
     bus lane open, and how riders are told.
