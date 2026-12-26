# Project audit: what 001 (UB traffic jam) set out to solve and what it has worked on, 8–23 December 2026

Read-only audit of local files, done 2026-12-23. Paths are under `projects/ub-traffic-jam/` unless they start with `moss/`. "Audit count" and "audit calculation" mark numbers worked out here from the linked files or from git. Everything else is what the linked file says. The files were read between 08:45 and 09:05; other work in the folder was going on at the same time, so line numbers can shift.

**The front pages were rewritten later the same day.** Quotes and line numbers here are from before that: git commit `5ab2269` for committed files. The links open the current pages.

Terms: J01–J19 are the project's hotspot numbers. J13 and J16 are the south-west and south-east corners of Sukhbaatar Square; J05 and J01 are West and East 4-way, the two ends of the Peace Avenue model. Model v1 is from 8 December, v2 from 18 December. Codes such as W1, K5 or B3 are scenario names in the linked study. "Trips done" is the share of a scenario's own vehicle trips that finish before the run ends.

## What does the project state as its problem, plan, stage gates and end product, and do the files agree?

### Takeaway
The stated problem is heavy peak-hour congestion, and the stated first job is to measure where, when, how bad and why it happens before proposing fixes. The files agree on that, but not on the current stage, the order for testing options, the end product, or whether junctions are the right focus.

### Cited Findings

**Problem and principles**
- Problem statement: "Ulaanbaatar has heavy congestion at peak hours. Before proposing fixes we need to know *where*, *when*, *how bad* and *why* — with data, not opinion." [README.md:6-7](../../README.md)
- MOSS principle 1: "No solution before the problem is measured." [moss/README.md:10](../../../../README.md) Principle 4: "A project only moves to the next stage when the current stage's exit criteria are met." [moss/README.md:13](../../../../README.md)
- Stage 1 asks five questions: where, when, how bad, is it getting worse, and who is affected "(cars, buses, taxis, emergency vehicles)". The list names vehicles, not passengers or people waiting. [01-understand/README.md:3-8](../../01-understand/README.md)

**Stages and gates**

| Stage | Task | Gate or deliverable | Source |
|---|---|---|---|
| 1 Understand | "Measure congestion across the city, find the hotspots, rank them." | "if congestion is clearly concentrated at identifiable junctions / road sections (visible in data), go to Stage 2. If not, rethink the scope." | [README.md:13-16](../../README.md) |
| 2 Research | "One research file per hotspot: geometry, signal timing, volumes, causes." | "every top-ranked hotspot has a documented, evidence-backed cause." | [README.md:18-20](../../README.md) |
| 3 Simulate | "calibrate it to today's jams, then test fixes" | "simulated UB map showing jams today vs. with each fix." | [README.md:22-26](../../README.md) |

**Plan and end product**
- The engineering plan (agreed 14 December) tests options in the order Avoid – Shift – Improve: "fewer/shorter trips, then other modes (bus, walking), then road and signal changes" [ENGINEERING-PLAN.md:10](../../ENGINEERING-PLAN.md), and "on the calibrated model" [ENGINEERING-PLAN.md:18](../../ENGINEERING-PLAN.md). It calls ground truth "the biggest gap" [ENGINEERING-PLAN.md:28](../../ENGINEERING-PLAN.md) and wants a city-level demand model beside the corridor model [ENGINEERING-PLAN.md:42-44](../../ENGINEERING-PLAN.md).
- End product in the plan: "A pilot proposal: **box-junction enforcement at Sukhbaatar Square** … with a before/after measurement plan." [ENGINEERING-PLAN.md:46-48](../../ENGINEERING-PLAN.md)
- The solution map (20 December) has a section "Why junction fixes alone cannot solve it" [SOLUTION-MAP.md:8](../../SOLUTION-MAP.md) and concludes: "junction work buys capacity and time. A lasting solution also changes **how many cars arrive, and when**, and gives people a real alternative to the car." [SOLUTION-MAP.md:20-21](../../SOLUTION-MAP.md)

**Where the files disagree**

| Topic | One file says | Another file says or shows |
|---|---|---|
| Current stage | "Stage 1 — Understand" [README.md:3](../../README.md), [moss/README.md:29](../../../../README.md) | Stage 2 "Started 2026-12-08" [02-research/README.md:3](../../02-research/README.md); Stage 3 has 11 simulation studies (audit count), the first from 8 December [03-solution-simulation/README.md:25-29](../../03-solution-simulation/README.md) |
| Measure first | "No solution before the problem is measured." [moss/README.md:10](../../../../README.md) | A document titled "engineering solution proposal (v0.2, 2026-12-08)" [sukhbaatar-square-solution.md:1](../../03-solution-simulation/sukhbaatar-square-solution.md), committed at 10:58 on day one; the project's first commit was at 07:39 (git log) |
| Order of testing | Avoid, then Shift, then Improve, on the calibrated model [ENGINEERING-PLAN.md:10](../../ENGINEERING-PLAN.md), [ENGINEERING-PLAN.md:18](../../ENGINEERING-PLAN.md) | Junction, signal and one-way options came first (8 December); demand and bus lane on 20 December [demand-v2.md:1](../../03-solution-simulation/demand-v2.md), [buslane-v2.md:1](../../03-solution-simulation/buslane-v2.md); every option on an uncalibrated model |
| End product | Box-enforcement pilot [ENGINEERING-PLAN.md:46-48](../../ENGINEERING-PLAN.md) | Jam map of UB [README.md:26](../../README.md); "Public report + map" [03-solution-simulation/README.md:50](../../03-solution-simulation/README.md); phase 2 "pilot the **clockwise one-way loop**" [sukhbaatar-square-solution.md:116-118](../../03-solution-simulation/sukhbaatar-square-solution.md) |
| Right focus | Causes 4–5 (junctions, U-turns, parking, signals) "are cheap and local — exactly what Stage 2 … and Stage 3 … can help with" [literature-review.md:84-86](../../01-understand/literature-review.md) | "the whole picture, not only junctions" [SOLUTION-MAP.md:1](../../SOLUTION-MAP.md); suggested order "levers 1, 3 and 4 now", so peak spreading and incident clearing beside junctions [SOLUTION-MAP.md:49-50](../../SOLUTION-MAP.md) |
| First detailed site | Peace Ave J05–J01, then J16 [ENGINEERING-PLAN.md:13](../../ENGINEERING-PLAN.md) | The letter to the Traffic Control Centre says the first detailed study is at Бөхийн өргөө (J14) [2026-12-21-zhut-data-request.md:17](../../01-understand/letters/2026-12-21-zhut-data-request.md); no J14 study exists (audit check) |
| Area for Stage 1 | "across the city" [README.md:14](../../README.md) | "2 weeks of travel times on the corridor" [ENGINEERING-PLAN.md:29](../../ENGINEERING-PLAN.md) |

- `SOLUTION-MAP.md` is not linked from either front page. Only three Stage 3 studies link to it (audit check).

### Inferences
- The problem statement and the solution map point the same way: measure the jam first, then work on the number and timing of cars and on buses as well as on junctions. Most daily work followed a narrower line: comparing junction designs around Sukhbaatar Square.
- The literature review's case for junctions is that they are cheap and within reach, not that they are the biggest cause. That is a fair reason for a scope, but no go/no-go record turns it into a decision.

### Gaps
- No file records a go/no-go decision, so it is not possible to tell whether starting Stages 2 and 3 on day one was a deliberate choice.

## Which exit criteria are met, partly met or not met?

### Takeaway
None of the 10 exit criteria is ticked; on the evidence in the files, 3 are partly met and 7 are not met. The model meets none of the plan's own calibration targets that can be checked.

### Cited Findings

| Stage | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | "Road network + signals mapped" [01-understand/README.md:28](../../01-understand/README.md) | Partly | Network built: 53,551 segments, 91 signalised junctions. "OSM is missing many of UB's traffic lights and has no real signal timings yet" [README.md:32-34](../../README.md) |
| 1 | "≥ 2 weeks of travel-time data on fixed routes" [01-understand/README.md:29](../../01-understand/README.md) | Not met | 12 rows for one Monday, 3 departure times, 9 usable [peace-ave-traveltimes.csv:1-13](../../data/observed/peace-ave-traveltimes.csv) |
| 1 | "Top 20 hotspots ranked with measured delay" [01-understand/README.md:30](../../01-understand/README.md) | Not met | 19 candidates. 5 have a delay measured by JICA (2022) [candidates.md:8-16](../../02-research/candidates.md), 0 have one measured by MOSS; J03, J08 and J11 have no location [hotspots.csv:4-12](../../02-research/hotspots.csv) |
| 1 | "Hypotheses … marked supported / not supported" [01-understand/README.md:31](../../01-understand/README.md) | Partly | Of 9 hypotheses, 6 are "supported by literature", 3 are open, 0 are tested with MOSS data [hypotheses.md:3-16](../../01-understand/hypotheses.md) |
| 2 | "Every top-20 hotspot has a completed file" [02-research/README.md:12](../../02-research/README.md) | Not met | 16 of 19 files exist [hotspots/README.md:7-27](../../02-research/hotspots/README.md); none has the template's Signal and Demand sections [_template-hotspot.md:10-15](../../02-research/_template-hotspot.md) (audit check) |
| 2 | "Each has a measured cause (not only an opinion)" [02-research/README.md:13](../../02-research/README.md) | Not met | All 16 files title the section "Cause (hypotheses from the image)", for example [J13.md:24](../../02-research/hotspots/J13.md). `main_cause`, `avg_delay_s`, `queue_m` and `peak_volume_veh_h` are empty in 19 of 19 rows [hotspots.csv](../../02-research/hotspots.csv) (audit check) |
| 2 | "Signal timings recorded for every signalised hotspot" [02-research/README.md:14](../../02-research/README.md) | Not met | `cycle_s` is empty in 19 of 19 rows [hotspots.csv](../../02-research/hotspots.csv); "No signal timings" [data/README.md:29-30](../../data/README.md) |
| 3 | "Base model calibrated" [03-solution-simulation/README.md:48](../../03-solution-simulation/README.md) | Not met | At full demand v2 is "stuck for every probe in all 3 seeds" where the estimated real trips take 8 and 16 min [peace-ave-calibration.md:137-138](../../03-solution-simulation/peace-ave-calibration.md) |
| 3 | "Each candidate fix simulated and ranked by benefit" [03-solution-simulation/README.md:49](../../03-solution-simulation/README.md) | Partly | Many fixes tested, all on uncalibrated models of Peace Ave and the square. "removing parking at hotspots" is on the list [03-solution-simulation/README.md:43-45](../../03-solution-simulation/README.md) but was never simulated (audit check) |
| 3 | "Public report + map" [03-solution-simulation/README.md:50](../../03-solution-simulation/README.md) | Not met | No report and no city jam map in the folder (audit check) |

- The Stage 1 deliverables `problem-report.md`, `hotspots-ranked.csv` and the go/no-go decision [01-understand/README.md:22-25](../../01-understand/README.md) do not exist (audit check).

**The plan's calibration targets** [ENGINEERING-PLAN.md:21-26](../../ENGINEERING-PLAN.md)
- Flows (GEH < 5 for 85 % of counts): cannot be tested, because there are no counts.
- Travel time within 15 %: not met. In the last calibration runs, at full synthetic demand, J05→J13 takes at least 3,330 s against 480 s observed, and J05→J01 at least 3,270 s against 960 s. Lower demand has not been tried on the corrected v2 [calibration-v2-step05.csv](../../03-solution-simulation/results/calibration-v2-step05.csv).
- A held-out weekday: none collected.
- Several seeds: one seed in v1 [peace-ave-corridor.md:109](../../03-solution-simulation/peace-ave-corridor.md), three in v2 with ranges [whatif-v2.md:23](../../03-solution-simulation/whatif-v2.md).
- Of the plan's four "Now" tasks [ENGINEERING-PLAN.md:36-40](../../ENGINEERING-PLAN.md), the three network fixes were done on 18 December [peace-ave-calibration.md:114-129](../../03-solution-simulation/peace-ave-calibration.md). The fourth, refitting demand, is still listed as "Next" [peace-ave-calibration.md:140-141](../../03-solution-simulation/peace-ave-calibration.md). The last calibration run is from 18 December, 08:01 (file dates in `output/calibration/`).
- The later studies use 40 % and 60 % of the synthetic demand "because 100 % gridlocks every scenario" [whatif-v2.md:65-66](../../03-solution-simulation/whatif-v2.md), not because either level matches observed travel times.

### Inferences
- Stages 2 and 3 started, and most of the work was done, without passing the Stage 1 gate.
- The partly met criteria are those that can be done at a desk. Everything that needs the street or an outside party is at or near zero.
- The project is 15 days old, so two weeks of travel times could have been collected in that time. By its own method this does not need the city's reply: public map layers and own GPS drives are named as sources [01-understand/README.md:13-15](../../01-understand/README.md).

### Gaps
- GitHub issues #1 and #2 are named as the place for Stage 1 data [whatif-v2.md:60-61](../../03-solution-simulation/whatif-v2.md). They were not read, because this audit covers local files only.

## Where did the effort go?

### Takeaway
Most effort went into simulating and showing solutions: by lines of code, 55 % is visualisation, 37 % simulation studies, 3 % calibration and 0 % collecting traffic data. After day one, Stage 1 received only 43 added lines, the data-request letter and its log.

### Cited Findings

**By date** (git log, 13 commits; 23 December from uncommitted files)

| Date | Commits | Added |
|---|---:|---|
| 8 Dec | 3 | Road network, literature review, history, hypotheses, hotspot list, first square and corridor simulations, solution proposal |
| 14 Dec | 2 | Calibration log (runs of 11 December), 3D city model |
| 18 Dec | 1 | Model v2, engineering plan, simulation pictures on the front page |
| 20 Dec | 4 | Satellite check of hotspots, junction what-ifs, HD video script, solution map, demand and bus-lane studies |
| 21 Dec | 1 | Draft of the data-request letter |
| 22 Dec | 2 | Two footbridge studies, J13/J16 package, system package, bus lane/islands/officer study; letter sent |
| 23 Dec | – | Chain-failure study, signal-free junction animation, 3D square replay with sound |

**By stage** (audit count; without `output/`, caches and these notes, and before the 08:59 edit of the data register)

| Part | Files | Words of text | Lines added in git, 8–22 Dec |
|---|---:|---:|---:|
| Front documents | 3 | 1,953 | 203 |
| 1 Understand | 7 | 3,425 | 361 (318 on day one) |
| 2 Research | 68 (46 are pictures) | 9,403 | 778 |
| 3 Simulate | 74 | 13,835 | 2,283 |
| Scripts | 37 | – | 4,602 |
| Data | 11 | 189 | 67 |

**Code by subject** (audit classification of 44 files, 6,670 lines, uncommitted files included)

| Subject | Files | Lines | Share |
|---|---:|---:|---:|
| Visualisation: GIF and video 1,098; 3D city 806; signal-free junction 701; 3D square replay and soundtrack 661; hotspot before/after pictures 256; charts and maps 179 | 24 | 3,701 | 55 % |
| Simulation studies: junctions and signals 1,322; buses 491; footbridges 404; demand 120; one-way loop and turn bans 115 | 14 | 2,452 | 37 % |
| Network and map building | 5 | 301 | 5 % |
| Calibration | 1 | 216 | 3 % |
| Collecting real traffic data | 0 | 0 | 0 % |

**Simulation runs** (audit count over the 13 scenario files in `03-solution-simulation/results/`)
- 338 rows, of which 41 repeat earlier rows, so 297 different runs. By study topic: junctions and geometry 194 rows (57 %), footbridges 84 (25 %), buses 36 (11 %), demand 24 (7 %).
- What the 297 runs change (a run can count more than once): signals or boxes 56 %, bus stops moved 38 %, footbridges or islands 38 %, bus lane or more buses 15 %, fewer cars 13 %, peak spread 3 %. Only 18 runs (6 %) change demand alone.
- Calibration: 107 runs, on 11 and 18 December.

**Pictures and data**
- 46 hotspot images, 17 charts, maps and stills, 8 GIFs, 3 interactive 3D pages, and 3 different films (4 MP4 files in `output/video/`, not in git).
- The 3D city model also gives one analysis result: 187 buildings stand in the strip needed for an extra lane near hotspots [03-solution-simulation/README.md:36-39](../../03-solution-simulation/README.md).
- Against that, one observed data file with 12 rows [peace-ave-traveltimes.csv:1-13](../../data/observed/peace-ave-traveltimes.csv) and two history tables [data/README.md:8-9](../../data/README.md).

**After "calibration comes first"**
- The solution map says "calibration comes first" [SOLUTION-MAP.md:18](../../SOLUTION-MAP.md) and is "the next step before these numbers are used for decisions" [SOLUTION-MAP.md:72-73](../../SOLUTION-MAP.md). The what-if study of the same day says calibration "comes next" [whatif-v2.md:59-61](../../03-solution-simulation/whatif-v2.md).
- On 22–23 December the project then added six more simulation studies and two 3D animations, and no calibration run (git log, file dates).
- Three other MOSS projects were started on 20–22 December: 002, 003 and 004 [moss/README.md:29-32](../../../../README.md) (dates from git log and file dates).

### Inferences
- Most work compares or shows solutions in the city centre. Very little measures the problem.
- The project named calibration as the next step on 18 and 20 December and then did other work, so the order of work did not follow its own notes.

### Gaps
- There is no time log. Lines, words, runs and commits are only rough stand-ins for hours.
- The split by subject is this audit's judgement. Some scripts serve two purposes; for example, the 3D city script also screens buildings.

## Which outcomes do the studies report, and does any count people or bus riders?

### Takeaway
Ten of the 11 simulation studies judge success by vehicles: delay per finished trip, share of vehicle trips done, and gridlock count. Only the newest, chain failure (23 December, not committed), uses people waiting for buses as its main result, and none reports delay per person.

### Cited Findings

| Study | Main outcome | Anything on people, bus riders or waiting? |
|---|---|---|
| Sukhbaatar Square, 8 Dec | Delay per trip, trips done [sukhbaatar-square-solution.md:40-44](../../03-solution-simulation/sukhbaatar-square-solution.md) | No |
| Peace Ave corridor, 8 Dec | Delay, trips done, gridlock [peace-ave-corridor.md:30-40](../../03-solution-simulation/peace-ave-corridor.md) | No. "No buses, pedestrians, parking manoeuvres or illegal stopping, which are big causes in UB" [peace-ave-corridor.md:108](../../03-solution-simulation/peace-ave-corridor.md) |
| What-ifs v2, 20 Dec | Trips done, delay [whatif-v2.md:36-43](../../03-solution-simulation/whatif-v2.md) | No. Buses run in the model but are not reported |
| Demand, 20 Dec | Delay, trips done, gridlock [demand-v2.md:15-24](../../03-solution-simulation/demand-v2.md) | No |
| Bus lane, 20 Dec | Delay, trips done, gridlock [buslane-v2.md:15-21](../../03-solution-simulation/buslane-v2.md) | No. A bus-lane study without a bus result |
| Mid-block footbridges, 22 Dec | Delay, trips done, gridlock [footbridge-v2.md:39-50](../../03-solution-simulation/footbridge-v2.md) | No. "The model has no pedestrians" [footbridge-v2.md:23](../../03-solution-simulation/footbridge-v2.md) |
| Square footbridges, 22 Dec | Same [square-footbridges.md:56-75](../../03-solution-simulation/square-footbridges.md) | Walk time of people still at street level, "not a comparison of walking times" [square-footbridges.md:77-78](../../03-solution-simulation/square-footbridges.md) |
| J13/J16 package, 22 Dec | Same, plus vehicles per hour at J13 and J16 [sw-se-package.md:57-72](../../03-solution-simulation/sw-se-package.md) | No |
| System package, 22 Dec | Same [system-package.md:54-65](../../03-solution-simulation/system-package.md) | No |
| Lanes, islands, officer, 22 Dec | Same [lanes-islands.md:9-18](../../03-solution-simulation/lanes-islands.md) | Buses that get through: 66, 101 and 78 of 120 [lanes-islands.md:20-26](../../03-solution-simulation/lanes-islands.md) |
| **Chain failure, 23 Dec** | **Minutes people wait for a bus** [chain-failure.md:13-21](../../03-solution-simulation/chain-failure.md) | **Yes** |

- A twelfth item, the signal-free junction animation, reports vehicles per hour and km/h, and is "Not a real UB junction" [no-signal-junction/README.md:12-23](../../03-solution-simulation/no-signal-junction/README.md).
- Chain-failure result: a 20-minute block at the square raises the mean bus wait from 1.2 to 3.6 min, with a worst case of 24 min; with the bus lane left open the mean is 1.5 min [chain-failure.md:6-8](../../03-solution-simulation/chain-failure.md). "Keeping the bus lane open is the only measure tested that clearly protects waiting people." Clear boxes and moved bus stops did not clearly shorten waits during the block [chain-failure.md:30-32](../../03-solution-simulation/chain-failure.md).
- The lanes study says of its bus result: "Each bus carries ~50-80 people, so this is the biggest gain for people, not shown in car stats" [lanes-islands.md:38](../../03-solution-simulation/lanes-islands.md). The bus counts are only in the text: they are not in [lanes-islands.csv](../../03-solution-simulation/results/lanes-islands.csv) and no script in `scripts/` produces them (audit check).
- The plan asks for level of service A–F [ENGINEERING-PLAN.md:9](../../ENGINEERING-PLAN.md) and the Stage 3 page for "bus travel time" [03-solution-simulation/README.md:20](../../03-solution-simulation/README.md). No study reports either (audit check).

**Three ways the main measure can mislead**
- *Fewer cars look better than they are.* "Trips done is a share of each scenario's own demand" [system-package.md:50](../../03-solution-simulation/system-package.md). The demand study, the bus-lane study and the solution map do not say this. Fewer vehicles arrive in total in these cases, and the people who no longer drive are counted nowhere (audit calculation, means of 3 seeds from [demand-v2.csv](../../03-solution-simulation/results/demand-v2.csv), [buslane-v2.csv](../../03-solution-simulation/results/buslane-v2.csv) and [system-package.csv](../../03-solution-simulation/results/system-package.csv)):

| Change | Share of own trips done | Vehicle trips finished |
|---|---|---|
| Today → 30 % fewer cars (D0 → D3) | 52 → 64 % | 3,279 → 2,860 |
| Bus lane + boxes → also 20 % fewer cars (L2 → L4) | 69 → 78 % | 4,322 → 3,919 |
| Junction package → also 30 % fewer cars (B1 → B3) | 75 → 91 % | 4,666 → 4,049 |

- *Peak spreading gets more time.* The three peak-spread scenarios (P1, C1, L3) run for 120 simulated minutes and the others for 90 [study_demand_v2.py:36](../../scripts/study_demand_v2.py), [study_demand_v2.py:95-100](../../scripts/study_demand_v2.py), [study_buslane_v2.py:120-125](../../scripts/study_buslane_v2.py). The demand study mentions "the longer window" but not the longer run [demand-v2.md:32-34](../../03-solution-simulation/demand-v2.md). Per simulated hour, P1 finishes 2,015 trips against 2,186 for today, and L3 2,415 against 2,881 for L2 (audit calculation).
- *Delay counts only finished trips* [buslane-v2.md:42](../../03-solution-simulation/buslane-v2.md). The lanes study calls this "survivor bias: fewer cars get through, the rest wait outside" [lanes-islands.md:42-43](../../03-solution-simulation/lanes-islands.md).

### Inferences
- Counting people would change at least one ranking. In the main table the hard bus lane (C1) looks slightly worse than the package without it (B1): 4,563 against 4,666 finished vehicle trips. But 35 more buses get through. At the file's own 50–80 people per bus, that is about 1,750–2,800 more people against about 100 fewer vehicle trips.
- On the same assumption the 120 buses in that run carry 6,000–9,600 people, the same order as the roughly 6,100 car trips beside them. Yet buses are 2 % of the vehicles in "trips done".
- The modelled gain from peak spreading could come from the extra 30 minutes alone. It needs a rerun of equal length before it is used.

### Gaps
- The 50–80 people per bus has no source in the file. No file holds bus loads, boardings, bus GPS or car occupancy, so a real per-person result cannot be worked out yet.
- Chain failure measures the wait for the next bus of any line, with one stop per direction and no passenger loads [chain-failure.md:47-53](../../03-solution-simulation/chain-failure.md).

## Which causes and levers have work behind them, and which do not?

### Takeaway
Junction management has most of the work, while the causes the project's own sources rank highest (car growth, a single centre, school start times) have no dedicated study. Of the nine levers, one is studied in depth (junctions), one in simple form (bus lane), three only as generic assumptions or side effects, and four not at all.

### Cited Findings

**Causes in the literature review**

| # | Cause | Weight given in the file | Work behind it |
|---|---|---|---|
| 1 | Cars grew far faster than roads | "every source agrees" [literature-review.md:19](../../01-understand/literature-review.md) | Flat cuts of 10–30 % in cars (13 % of runs). Nothing on growth or policy |
| 2 | Network too small and badly connected | Six railway crossings, "all overloaded" [literature-review.md:27-31](../../01-understand/literature-review.md) | Satellite notes for J09 and J10. Not modelled |
| 3 | One centre, long trips | "the biggest cause", city transport official [literature-review.md:33-36](../../01-understand/literature-review.md) | None. Trips in the model are random [peace-ave-corridor.md:105](../../03-solution-simulation/peace-ave-corridor.md) |
| 4 | Junctions poorly managed | "most relevant to MOSS Stage 2" [literature-review.md:41](../../01-understand/literature-review.md) | Most studies (56 % of runs change signals or boxes) |
| 5 | Parked cars | Named by JICA and the World Bank [literature-review.md:49-51](../../01-understand/literature-review.md) | Notes only; never simulated |
| 6 | Weak public transport | "Buses ≈ 2 % of vehicles but >60 % of people depend on them" [literature-review.md:53-54](../../01-understand/literature-review.md) | Bus lane, moved stops, chain failure. The model has 2 bus lines with 1 stop each way [whatif-v2.md:67](../../03-solution-simulation/whatif-v2.md) |
| 7 | Behaviour and enforcement | [literature-review.md:59-60](../../01-understand/literature-review.md) | Box and bus-lane runs assume that everyone obeys; partial compliance not tested |
| 8 | School start times | "second biggest cause", city transport official [literature-review.md:62-64](../../01-understand/literature-review.md) | Three scenarios spread all trips over 90 min instead of 60. No school data |
| 9 | Road condition, flooding | [literature-review.md:66-67](../../01-understand/literature-review.md) | None |

**Levers in the solution map** [SOLUTION-MAP.md:27-37](../../SOLUTION-MAP.md)

| # | Lever | Suggested timing [SOLUTION-MAP.md:49-50](../../SOLUTION-MAP.md) | Work behind it |
|---|---|---|---|
| 1 | Spread the peak | Now | 3 generic scenarios (P1, C1, L3); no school or office data |
| 2 | Avoid trips | – | Flat percentage cuts only |
| 3 | Run junctions properly | Now | Most studies |
| 4 | Clear incidents fast | Now | Chain failure simulates a 20-minute block, but no faster clearance [chain-failure.md:13-21](../../03-solution-simulation/chain-failure.md) |
| 5 | Make the bus faster than the car | Next | Bus lane kept clear; no bus priority at signals, routes or school buses |
| 6 | Price | Parking next | None |
| 7 | Slow fleet growth | – | None |
| 8 | Build missing links | Later | None |
| 9 | Change where people live and work ("Root cause") | – | None |

- The city-level demand model, needed for levers such as school times and parking prices because "SUMO cannot test school times or parking prices city-wide" [SOLUTION-MAP.md:87-88](../../SOLUTION-MAP.md), has no file (audit check).
- Footbridges are not among the nine levers but took 84 of 338 result rows. Findings: mid-block bridges "not measurably" useful [footbridge-v2.md:6](../../03-solution-simulation/footbridge-v2.md); bridges at the square help "only when many people cross" [square-footbridges.md:7-12](../../03-solution-simulation/square-footbridges.md).
- Of six scenarios planned from other cities [similar-cases.md:65-70](../../01-understand/similar-cases.md): signal retiming and a simple bus lane are done; U-turn/parking removal is half done (turn bans at the square only); staggered school times and a congestion charge are not done; odd/even plates were run only as 30 % fewer cars, and "This model does not reproduce UB's 2023 odd/even result" [demand-v2.md:35-36](../../03-solution-simulation/demand-v2.md).

**Places**
- 8 of 19 hotspots lie inside the only area with simulated traffic, about 4.8 × 1.8 km: J01, J05, J13, J14 and J16–J19 (audit check of the hotspot notes against [build_corridor_v2.py](../../scripts/build_corridor_v2.py)).
- JICA's five worst junctions by delay are J01–J05 [candidates.md:10-16](../../02-research/candidates.md). J02 and J04 are outside the model and J03 has no location. J01 and J05 are inside but have no study of their own.
- The studies centre on J13 and J16, which came from a contributor's local knowledge [candidates.md:33-42](../../02-research/candidates.md). J13 is also in a UNESCAP volume table [candidates.md:51-52](../../02-research/candidates.md).
- Fixing them moves the queue: "Each junction fixed hands the queue to the next one"; past that point "the corridor needs fewer cars … or a J05 fix" [sw-se-package.md:96-100](../../03-solution-simulation/sw-se-package.md).

### Inferences
- The project has worked on the cause it can change cheaply, as its literature review recommended. It has not worked on what its sources call the biggest causes.
- More corridor simulations will not close this gap, because the corridor model cannot test levers 1, 2 and 6 for the whole city.

### Gaps
- It is not known how much of the city's delay happens at J13 and J16. The hypothesis that "A small number of junctions cause most of the delay" is still open [hypotheses.md:8](../../01-understand/hypotheses.md), and the Stage 1 gate depends on it.

## What has the project itself measured in the real city?

### Takeaway
Nothing in the street: no vehicle counts, signal timings or GPS runs. Its only travel-time data are nine usable estimates from a Google-based directions service, for one Monday, one direction and 3.3 km of one avenue.

### Cited Findings
- **Travel times.** 12 rows collected on 11 December for Monday 14 December, at 08:30, 18:00 and 03:00. The three westbound rows are marked unusable [peace-ave-traveltimes.csv:1-13](../../data/observed/peace-ave-traveltimes.csv). West to East 4-way: 16, 22 and 8 min [peace-ave-calibration.md:12-16](../../03-solution-simulation/peace-ave-calibration.md).
- The log says these are "**typical** estimates, not our own field runs" [peace-ave-calibration.md:8-10](../../03-solution-simulation/peace-ave-calibration.md), but its heading and tables call them "measured" [peace-ave-calibration.md:6](../../03-solution-simulation/peace-ave-calibration.md), [peace-ave-calibration.md:31](../../03-solution-simulation/peace-ave-calibration.md).
- The routes start about 205 m east of J05 and end about 160 m west of J01, "so travel times skip both end junctions" [hotspots/README.md:35](../../02-research/hotspots/README.md). J01 has the city's worst delay in the JICA survey [J01.md:7](../../02-research/hotspots/J01.md).
- Use: only as the calibration target, which the model does not meet.
- **Satellite images.** One image for each of 16 hotspots, mostly from March–April 2026, read by eye: "One snapshot each, not an average" [hotspots/README.md:3](../../02-research/hotspots/README.md). Used for cause hypotheses and to choose the fixes in the what-if study [whatif-v2.md:9-11](../../03-solution-simulation/whatif-v2.md).
- **Live traffic.** One look at Google's live layer, on Sunday 20 December [J16.md:21](../../02-research/hotspots/J16.md).
- **Local knowledge.** A contributor reported the square's corners [candidates.md:33-37](../../02-research/candidates.md). The project owner reported the bus lane [SOLUTION-MAP.md:77-78](../../SOLUTION-MAP.md) and the yellow boxes [J13.md:34](../../02-research/hotspots/J13.md).
- **Assumed, not measured.** Pedestrians: 200 or 600 per hour per crossing, "no real counts yet" [square-footbridges.md:86-88](../../03-solution-simulation/square-footbridges.md). Signals: a default 90 s cycle everywhere [data/README.md:29-30](../../data/README.md). Demand: synthetic random trips [peace-ave-corridor.md:105](../../03-solution-simulation/peace-ave-corridor.md).
- **Requests.** One, to the Traffic Control Centre (ЗХУТ), sent 22 December, two weeks after the start; no answer yet [requests.md:5](../../01-understand/requests.md). It asks for signal timings, counts, 1–3 months of speed history and camera access [2026-12-21-zhut-data-request.md:21-24](../../01-understand/letters/2026-12-21-zhut-data-request.md). It does not ask for bus GPS, which the literature review lists as data to request [literature-review.md:90-92](../../01-understand/literature-review.md).
- Of the six items under "Ground truth needed" [ENGINEERING-PLAN.md:28-34](../../ENGINEERING-PLAN.md), only that request has been made.
- The data register now lists six datasets [data/README.md:6-13](../../data/README.md). The travel times, satellite images and building data were added on 23 December at 08:59, during this audit and not by it; the edit is not committed. The rule is that every dataset has a line there [moss/CONTRIBUTING.md:12](../../../../CONTRIBUTING.md).

### Inferences
- The real-world inputs to the model are the OpenStreetMap network, OSM lane tags at J16 and nine travel-time estimates that it does not yet match. Volumes, turning shares, signal plans, bus loads and pedestrian numbers are all assumed.
- The plan's cheapest missing items are repeated travel-time queries, stopwatch signal timings and 15-minute counts at J05, J13, J16 and J01. None depends on the city's reply.

### Gaps
- Field work that was done but not saved in the folder would not be visible here.

## Which errors and withdrawn results are recorded, and which statements depend on them?

### Takeaway
The project records its mistakes openly, but the corrections stay in the study where they were found. The most important, from 23 December, says gains in the earlier bus-model studies "may be overstated" and must be re-run before quoting, yet no document that quotes them carries a warning.

### Cited Findings

| # | Error or withdrawn result | Statements that depend on it and are still up |
|---|---|---|
| 1 | The finding "demand 2.5× too high" is withdrawn [peace-ave-calibration.md:93-94](../../03-solution-simulation/peace-ave-calibration.md) | None on the front pages |
| 2 | v1 jams are deadlocks: "a model artifact, not UB behaviour" [peace-ave-calibration.md:88-92](../../03-solution-simulation/peace-ave-calibration.md) | Both GIFs and all three charts on the front page [README.md:42-53](../../README.md); the MOSS front picture [moss/README.md:36](../../../../README.md); "up to 64 %" and "doubles trips completed" [03-solution-simulation/README.md:25-29](../../03-solution-simulation/README.md) |
| 3 | The 0.9 s reaction-time setting made cars collide; the "moving queues" "were largely this artefact". Without collisions both models gridlock at full demand [peace-ave-calibration.md:132-138](../../03-solution-simulation/peace-ave-calibration.md) | "a reaction time of 0.9 s instead of 1.0 s removes the deadlocks" [03-solution-simulation/README.md:31-34](../../03-solution-simulation/README.md) |
| 4 | The one-way loop makes things worse once pedestrians are in the model (72 → 66 %) [sw-se-package.md:17-18](../../03-solution-simulation/sw-se-package.md): "it reverses the no-pedestrian result and needs a closer look before either is used publicly" [sw-se-package.md:108-109](../../03-solution-simulation/sw-se-package.md) | Front-page GIFs [README.md:42-49](../../README.md); MOSS front picture [moss/README.md:36](../../../../README.md); "the clockwise square loop is best" [03-solution-simulation/README.md:28-29](../../03-solution-simulation/README.md); "most robust geometric fix" and the phase 2 pilot [sukhbaatar-square-solution.md:101](../../03-solution-simulation/sukhbaatar-square-solution.md), [sukhbaatar-square-solution.md:116-118](../../03-solution-simulation/sukhbaatar-square-solution.md); "still the biggest lever" [whatif-v2.md:57-58](../../03-solution-simulation/whatif-v2.md) |
| 5 | **Bus stops 10 m long for 12 m buses in the "today" case, and a bus lane cut at 10 places, including J13 and J16** [chain-failure.md:36-42](../../03-solution-simulation/chain-failure.md) | See the list below |
| 6 | Bus lane: right turns must be checked "before using this result in public" [buslane-v2.md:32-33](../../03-solution-simulation/buslane-v2.md) | "**Enforcement first**" [SOLUTION-MAP.md:68-69](../../SOLUTION-MAP.md) |
| 7 | Officer study: one run with the wrong signal program and one false 87 % were thrown away; up to about 3 points of the gain may be the controller itself [lanes-islands.md:84-87](../../03-solution-simulation/lanes-islands.md), [lanes-islands.md:93-96](../../03-solution-simulation/lanes-islands.md) | "81 % vs 67 %" [lanes-islands.md:53-54](../../03-solution-simulation/lanes-islands.md) |
| 8 | The model does not reproduce the 2023 odd/even result; "its capacity is too low" [SOLUTION-MAP.md:17-18](../../SOLUTION-MAP.md) | All demand results |
| 9 | Hotspot points J02 and J12 are not at the real place [hotspots/README.md:29](../../02-research/hotspots/README.md); J01 and J05 are 160–205 m off [J01.md:7](../../02-research/hotspots/J01.md), [J05.md:7](../../02-research/hotspots/J05.md) | The front-page map [README.md:55-57](../../README.md); [hotspots.csv](../../02-research/hotspots.csv) is unchanged since 8 December |

- Model v2 has not left the gridlock problem of error 2 behind: "Gridlock teleports stay in the hundreds everywhere" [demand-v2.md:27-28](../../03-solution-simulation/demand-v2.md), and it "jams even at 42 % of the synthetic demand, so its capacity is too low" [demand-v2.md:3-5](../../03-solution-simulation/demand-v2.md).

**Statements that depend on error 5**
- The stop length comes from one line of code [study_whatif_v2.py:148](../../scripts/study_whatif_v2.py) that the later bus studies reuse. The error is confirmed in W0, L0, L1 and K0; "other near-side runs use the same code". The packages used 60 m stops, so gains of "today vs package" may be overstated [chain-failure.md:38-40](../../03-solution-simulation/chain-failure.md).
- Affected "today vs package" figures: "+25 points of trips completed" [SOLUTION-MAP.md:11-12](../../SOLUTION-MAP.md); the solution map's results table and conclusions [SOLUTION-MAP.md:57-73](../../SOLUTION-MAP.md); 49 → 75 → 91 % [system-package.md:9-21](../../03-solution-simulation/system-package.md); 49 → 72 % [sw-se-package.md:12-16](../../03-solution-simulation/sw-se-package.md); the lanes and officer tables, which also have the cut bus lane [lanes-islands.md:9-18](../../03-solution-simulation/lanes-islands.md), [lanes-islands.md:61-68](../../03-solution-simulation/lanes-islands.md); the 3D film's 49 → 81 % [square-3d/README.md:23-24](../../03-solution-simulation/square-3d/README.md).
- With both errors fixed, the mean bus wait with no incident fell from 6.0 to 1.4 min in one seed [chain-failure.md:44-45](../../03-solution-simulation/chain-failure.md).
- In the corrected model at 40 % of demand, "today" finishes 3,447 vehicle trips with 463 gridlock events, against 2,966 and 835 before [chain-failure.csv](../../03-solution-simulation/results/chain-failure.csv), [sw-se-package.csv](../../03-solution-simulation/results/sw-se-package.csv) (audit calculation). The corrected case also adds the bus lane and runs buses for longer, so the difference does not come from the two errors alone.
- Clear boxes plus moved stops still help in the corrected model: 3,857 finished trips against 3,447, or +12 % (A6 against A0, [chain-failure.csv](../../03-solution-simulation/results/chain-failure.csv), audit calculation).

**Small mismatches found in this audit** (the other published means match the result files)
- Collisions: "0 in every run except W5 at 60 % (3 in one seed)" [whatif-v2.md:45](../../03-solution-simulation/whatif-v2.md), but [whatif-v2.csv](../../03-solution-simulation/results/whatif-v2.csv) has 11 in 5 of 36 runs. "0 collisions in all 30 runs" [footbridge-v2.md:52](../../03-solution-simulation/footbridge-v2.md), but [footbridge-v2.csv](../../03-solution-simulation/results/footbridge-v2.csv) has 3 runs with one. "0 collisions" [square-footbridges.md:77](../../03-solution-simulation/square-footbridges.md), but [square-footbridges.csv](../../03-solution-simulation/results/square-footbridges.csv) has 27 in 18 of 54 runs.
- "No seed ranges overlap between B0, B1 and B3" [system-package.md:21](../../03-solution-simulation/system-package.md) holds for trips done and gridlock, not for delay at 60 % demand (B0 686–806 s, B1 494–696 s, [system-package.csv](../../03-solution-simulation/results/system-package.csv)).
- The claim that the best package "would be gone in 2–3 years" uses +9.5 % vehicles a year [SOLUTION-MAP.md:10-12](../../SOLUTION-MAP.md). The project's own statistics table gives +6.1 % a year for 2012–2025 and −0.2 % for the last year [ub-vehicles-nso.csv](../../data/processed/ub-vehicles-nso.csv) (audit calculation). The "+25 points" package also includes 20 % fewer cars, so it is not a junction fix alone [SOLUTION-MAP.md:59-65](../../SOLUTION-MAP.md).

### Inferences
- **Keeping boxes clear is the best-supported fix in the model.** Trips done rise in all 12 seed pairs that test it alone (W0 → W1 and K0 → K1, +3 to +17 points), and it also helped in v1. Both sides of those pairs contain error 5, so the comparison is even but not yet corrected. It also assumes full compliance on an uncalibrated model.
- **The loop's result is the least settled.** Without pedestrians, trips done rose in all 6 seed pairs (W4 → W5); with pedestrians they fell in all 6 (K5 → K6).
- The plan's end product, box enforcement, therefore rests on firmer ground than the option shown on the front pages.

### Gaps
- The effect of error 5 on each study is unknown until the studies are re-run.
- Yellow boxes are "reported … as painted in 2026" but not confirmed by a photo [J13.md:34](../../02-research/hotspots/J13.md), so the starting point for the planned pilot is not known.

## Which front-page statements could mislead a reader about certainty?

### Takeaway
Both front pages say clearly that the demand is synthetic and the model is not calibrated. Their simulation pictures still show the one-way loop, from the oldest model, although a later study reversed that result and advised a closer look before public use.

### Cited Findings

| Statement | Why it could mislead |
|---|---|
| "Status: Stage 1 — Understand" [README.md:3](../../README.md), [moss/README.md:29](../../../../README.md) | It sits above pictures of a tested solution. Nearly half the project's text and most of its code are for Stage 3, and no Stage 1 criterion is fully met |
| "Use them to compare options, not as a forecast." [README.md:39-40](../../README.md) | The comparison itself is not stable: the loop went from best to worse than the package without it [sw-se-package.md:17-18](../../03-solution-simulation/sw-se-package.md), and the package gains need a re-run [chain-failure.md:38-40](../../03-solution-simulation/chain-failure.md) |
| GIFs "today (top) vs a clockwise one-way loop" [README.md:42-49](../../README.md) | "Today" is guessed 90 s signals and random trips, without buses or pedestrians [peace-ave-corridor.md:103-109](../../03-solution-simulation/peace-ave-corridor.md). Its jams were later called "a model artifact, not UB behaviour" [peace-ave-calibration.md:92](../../03-solution-simulation/peace-ave-calibration.md) |
| Three result charts [README.md:51-53](../../README.md) | All from v1 with one random seed [sukhbaatar-square-solution.md:135-136](../../03-solution-simulation/sukhbaatar-square-solution.md). No v2 study is shown or linked, apart from the calibration log |
| "**Where the city jams**" [README.md:55-57](../../README.md) | The picture's own title says "candidate traffic hotspots" [ub-hotspots.png](../../data/processed/ub-hotspots.png). It shows 16 points: 2 at the wrong place [hotspots/README.md:29](../../02-research/hotspots/README.md) and 5 from a contributor's report [candidates.md:33-42](../../02-research/candidates.md). Three hotspots without a location are missing. None was measured by MOSS |
| Caption "Synthetic demand, not yet calibrated." [moss/README.md:36](../../../../README.md) | True, but it does not say that the loop's advantage was later reversed |
| "Every number in a report can be rebuilt from data + scripts in the repo." [moss/README.md:12](../../../../README.md) | Not yet true for 001: no script produces the bus counts [lanes-islands.md:20-26](../../03-solution-simulation/lanes-islands.md) or the travel-time file, which is listed as "desk research" [data/README.md:11](../../data/README.md) (audit check) |

**On the Stage 3 page, one click away**
- "cut delay by up to 64 % in the model" [03-solution-simulation/README.md:25-26](../../03-solution-simulation/README.md) is the lowest of three demand levels, with one seed. At the highest level the gain was 29 % [sukhbaatar-square-solution.md:40-44](../../03-solution-simulation/sukhbaatar-square-solution.md).
- "the clockwise square loop is best" [03-solution-simulation/README.md:28-29](../../03-solution-simulation/README.md) and "0.9 s … removes the deadlocks" [03-solution-simulation/README.md:31-34](../../03-solution-simulation/README.md) are both out of date.
- The page lists 4 pieces of work [03-solution-simulation/README.md:23-41](../../03-solution-simulation/README.md). The nine studies made since 20 December are not on it.

**What is done well**
- The main caveat is in bold on the front page [README.md:39](../../README.md). Nearly every study says "not a forecast" (for example [chain-failure.md:10](../../03-solution-simulation/chain-failure.md)) and has a limits section. Most v2 studies give ranges over three seeds, and failed runs are recorded instead of hidden.

### Inferences
- The main risk is the choice of pictures, not a wrong number. A new reader will conclude that the project has found a fix for UB's jam, and that the fix is the loop.
- Four changes would remove most of the risk: replace or label the loop pictures, rename the map to "candidate hotspots", add the re-run warning to the solution map and the package studies, and update the Stage 3 page.

### Gaps
- The front page, solution map and Stage 3 page match what is pushed to GitHub (`origin/main`). The project treats it as public ("this public copy" [2026-12-21-zhut-data-request.md:4](../../01-understand/letters/2026-12-21-zhut-data-request.md)), but this was not checked online.
- A Facebook group post is mentioned [lanes-islands.md:3](../../03-solution-simulation/lanes-islands.md). Which numbers or films were shared there was not checked.
