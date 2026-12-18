# Engineering plan

How this project is run as a traffic-engineering study, not just a simulation.
Agreed 2026-12-14, saved 2026-12-18. The stage plan is in the [README](README.md);
this file says how each stage is done and when it is good enough.

## Methods it follows
- **FHWA Traffic Analysis Toolbox, Vol. III** (microsimulation guidelines): the 7-step process below.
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

## Ground truth needed (the biggest gap)
- **Stage 1 exit**: 2 weeks of travel times on the corridor, and a ranked top-20 hotspot list.
- **Video turning counts** at J05, J13, J16 and J01 (morning and evening peak, 15-minute bins).
- **Signal timings** by stopwatch (cycle, greens, phases), and when police control junctions by hand.
- **Own GPS runs** along Peace Ave, both directions.
- **One held-out weekday** for validation.
- Ask UB Traffic Control Center (UBTCC) for signal plans and detector counts before collecting by hand.

## Now: error checking on Peace Ave (before more calibration)
- Add the traffic lights missing from OSM between J05 and J13 (why the west half never congests).
- Extend the model area west; it ends only ~300 m west of J05, so through traffic from the west is missing.
- Fix lane-to-turn mapping at J16 (SE corner of Sukhbaatar Square).
- Then refit demand with the provisional driver settings (minGap 2.0 m, tau 0.9 s).

## Beyond SUMO
- Add a city-level demand model next to the SUMO corridor models, so Avoid and Shift options
  (trip changes, mode shift) can be tested, not only road changes.

## End product
- A pilot proposal: **box-junction enforcement at Sukhbaatar Square** (cars may not enter the
  junction unless they can leave it), with a before/after measurement plan.
