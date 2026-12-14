# Stage 3 — Solution and simulation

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
4. **Calibrate:** tune until simulated travel times and queues match measured
   ones within ~15 % at the top hotspots — method and papers: [calibration-literature.md](calibration-literature.md)
5. **Scenarios:** one folder per fix in `scenarios/<name>/`, each a diff on the base
   network or signal plan
6. **Compare:** total delay, travel time on key routes, queue length, bus travel time
7. **Map:** jam map of UB — base vs each scenario

## Studies

- **[Sukhbaatar Square ring](sukhbaatar-square-solution.md)** (2026-12-08) — first scenario test:
  box-junction enforcement + 60 s coordinated cycle cut delay by up to 64 % in the model.
- **[Peace Ave corridor, West 4-way to East 4-way](peace-ave-corridor.md)** (2026-12-08) — same
  options on the whole central corridor: box enforcement doubles trips completed (27 % → 50 %),
  the clockwise square loop is best, but the corridor stays over capacity.

- **[Peace Ave calibration log](peace-ave-calibration.md)** (2026-12-11) — measured travel times
  vs model. With SUMO's default drivers the model jams by junction deadlock, not by queues;
  a reaction time of 0.9 s instead of 1.0 s removes the deadlocks. The west half (J05–J13)
  never congests at any demand, so it needs local fixes before the demand level can be fitted.

## Fix types to test
Signal retiming / coordination (green wave), adaptive signals, turn bans,
lane re-marking, bus lanes, removing parking at hotspots, junction redesign.

## Exit criteria
- [ ] Base model calibrated
- [ ] Each candidate fix simulated and ranked by benefit
- [ ] Public report + map
