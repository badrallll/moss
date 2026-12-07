# Stage 3 — Solution and simulation

## Tools (all open source)
- **OpenStreetMap** — road network, signals
- **SUMO** (Eclipse SUMO, https://eclipse.dev/sumo/) — traffic simulation
  (`brew install sumo` or the official installer)
- **Python** — data prep and result charts

## Pipeline
1. `scripts/fetch_ub_osm.py` → `data/raw/ub.osm` (roads + signals)
2. `scripts/build_sumo_net.sh` → `ub.net.xml` (SUMO network)
3. Demand: build routes from Stage 1/2 counts (`routeSampler.py` / `flowrouter.py`)
4. **Calibrate:** tune until simulated travel times and queues match measured
   ones within ~15 % at the top hotspots
5. **Scenarios:** one folder per fix in `scenarios/<name>/`, each a diff on the base
   network or signal plan
6. **Compare:** total delay, travel time on key routes, queue length, bus travel time
7. **Map:** jam map of UB — base vs each scenario

## Fix types to test
Signal retiming / coordination (green wave), adaptive signals, turn bans,
lane re-marking, bus lanes, removing parking at hotspots, junction redesign.

## Exit criteria
- [ ] Base model calibrated
- [ ] Each candidate fix simulated and ranked by benefit
- [ ] Public report + map
