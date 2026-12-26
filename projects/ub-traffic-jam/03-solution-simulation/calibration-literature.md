# Calibrating the UB model with little data: what papers say

Desk research, 2026-12-11, for Stage 3 step 4 ("Calibrate"). Claims are as the sources
state them and **not yet checked by MOSS**. Sources were read as abstracts or summaries,
not as full text. Full-text reading is flagged where it is still needed.

## The problem
The UB network (53.5k road segments) has no detector feed, no signal timings and only a few
counts (JICA 2019, if we get them). Standard calibration needs link counts on many roads.
We need a method that works mainly from **travel times / speeds**, which can be collected cheaply.

## Papers

| # | Paper | What it does | Why it matters for UB |
|---|---|---|---|
| 1 | Zhang, Li, Arora, Pierce, Osorio (Google), *Traffic Simulations: Multi-City Calibration of Metropolitan Highway Networks*, IEEE ITSC 2024 — [arXiv 2501.04783][zhang24] | Calibrates travel demand (OD) from **path-level travel times** instead of scarce segment counts. 6 metro networks, 54 scenarios. Beats SPSA by 43.5 % on average (max 80 %) with fewer simulation runs. | Closest match to our situation: travel times are the one thing we can collect at scale (Google routing times). **Highways only.** Urban signalised network is untested. Read full text for the algorithm. |
| 2 | Arora, …, Osorio, Tsogsuren (Google), *An Efficient Simulation-Based Travel Demand Calibration Algorithm for Large-Scale Metropolitan Traffic Models*, 2021 — [arXiv 2109.11392][arora21] | OD calibration via a metamodel: a linear analytical network model whose size grows only with the number of roads that have data. Salt Lake City peak, using counts. | Shows OD calibration can scale to a city-size network. Needs counts, so it fits UB only if we get JICA / Traffic Control Centre counts. |
| 3 | Pramanik et al., *Modeling Traffic Congestion in Developing Countries using Google Maps Data*, 2020 — [arXiv 2011.02359][pramanik20] | Collects congestion data cheaply from the **Google Maps traffic layer** (Dhaka). Simple models (HA, SVR, ARIMA) predict congestion. Weekday and weekend patterns differ strongly. | A cheap way to get a **where/when jam map** of UB to calibrate against, without an API bill. Also tells us to calibrate weekdays separately. |
| 4 | Jayasinghe et al., *Calibration of SUMO Microscopic Simulator for Sri Lankan Traffic Conditions*, EASTS 2021 — [pdf][jayasinghe21] | Automated **SPSA** calibration in **SUMO** of 1 car-following + 4 lane-changing parameters on a Colombo corridor. Speed MAPE ≈ 15.6 %. | Same tool (SUMO), a developing-country city, aggressive driving. Gives us a starting list of driver parameters to tune and a realistic target error. |
| 5 | Stang & Bogenberger, *Calibration of Microscopic Traffic Simulation in an Urban Environment Using GPS-Data*, SUMO User Conference 2024 — [slides][stang24] | Two-step: counts → routes with **Integer Linear Programming** (SUMO `routeSampler` / `flowrouter`), then an **evolutionary algorithm** tunes driver parameters against speeds. Friedrichshafen, 3 km, 100 detectors. | Exactly the SUMO tool chain our README already plans (step 3). Good template for a single corridor such as Peace Ave. |
| 6 | FHWA, *Traffic Analysis Toolbox Vol. III: Guidelines for Applying Traffic Microsimulation Modeling Software*, 2019 update — [link][fhwa19] | Standard calibration and acceptance targets for microsimulation. | Where our "within ~15 %" target comes from. GEH < 5 and travel times within 15 %, each in more than 85 % of cases, are the example targets of the **2004** edition ([section 5](https://ops.fhwa.dot.gov/trafficanalysistools/tat_vol3/sect5.htm)). The 2019 edition tests against how much real days vary, and says options may only be compared after the calibrated model is accepted ([chapter 1](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter1.htm)). Checked 2026-12-23. |

Also seen, not yet read: Mahajan et al. 2023 (TUM), *One-shot heuristic and ensembling for
automated calibration of large-scale traffic simulations* — [pdf][mahajan23] (a SUMO, large
network; the scrape timed out); Hellinga 1998, *Requirements for the calibration of traffic
simulation models* — [pdf][hellinga98].

## What this means for MOSS: a calibration plan

1. **Split calibration in two layers** (papers 4, 5):
   - *Demand* (how many cars, from where to where): the big error source.
   - *Driver/junction behaviour* (gap acceptance, lane changing, junction blocking): tune after demand.
2. **Demand from travel times, not counts** (papers 1, 3). Collect peak and off-peak travel times
   for ~30–50 routes across UB, on weekdays and separately on weekends. Cheapest source: Google routing
   travel-time estimates. Each needs a cost and terms check before use.
   Then adjust OD demand until simulated route times match.
3. **Use counts where we have them** (papers 2, 5). If JICA 2019 or Traffic Control Centre counts
   arrive, feed them to `routeSampler` as a second target.
4. **Driver parameters** (paper 4): start with the Colombo set (one car-following and four
   lane-changing parameters), tuned by SPSA. Add junction-blocking behaviour, because box
   blocking is the main mechanism in our Sukhbaatar Square study.
5. **Acceptance target** (paper 6): route travel times within 15 % on ≥ 85 % of routes at peak.
   Add GEH < 5 once we have counts.
6. **Local adjustment per junction, on top of the global set** (decision 2026-12-11): each hotspot
   behaves differently (real signal timing, lane use, box blocking, U-turns, parked cars), so
   calibration happens junction by junction, not with one city-wide set alone. Order:
   global driver parameters first, then per-junction fixes only where that junction's simulated
   queue or travel time is still off. SUMO knobs per location: signal program (`tlLogic`),
   `keepClear` on junctions/connections (box blocking), lane count and allowed turns
   (U-turns), edge speed and width (parking), and `calibrator`s on edges with counts.
   Every local adjustment is recorded in that hotspot's file in `02-research/hotspots/`, with
   the observation that justifies it. Guard against overfitting: with few measurements per
   junction, a knob without evidence can fit anything. Check each adjusted junction against
   a measurement **not** used to tune it, such as another day or the off-peak period.
7. **Start small:** calibrate the Peace Ave corridor first (it already has a study), then the
   whole city.

## Open questions
- Does Google's traffic layer cover UB side streets well enough? Check on a few known hotspots.
- Paper 1 is for highways. Test whether it works on UB's signal-controlled streets before trusting it.
- Read papers 1, 4 and 6 in full before building the calibration script.

[zhang24]: https://arxiv.org/abs/2501.04783
[arora21]: https://arxiv.org/abs/2109.11392
[pramanik20]: https://arxiv.org/abs/2011.02359
[jayasinghe21]: http://www.easts.info/on-line/proceedings/vol.13/pdf/PP2973_R1_F.pdf
[stang24]: https://eclipse.dev/sumo/documents/2024/slides1-3.pdf
[fhwa19]: https://ops.fhwa.dot.gov/publications/fhwahop18036/foreword.htm
[mahajan23]: https://mediatum.ub.tum.de/doc/1701188/r7f5kelcjhmuxcszopcmuaxq8.mahajan2023.pdf
[hellinga98]: https://www.civil.uwaterloo.ca/bhellinga/publications/publications/csce-1998-calibration.pdf
