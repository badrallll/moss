# Stage 1 — Understand the problem

## Questions
1. Where does traffic jam? (road sections, junctions, traffic lights)
2. When? (hour of day, weekday vs weekend, season, school term, plate-restriction day)
3. How bad? (speed vs free-flow speed, delay per vehicle, queue length)
4. Is it getting worse year to year?
5. Who is affected? (cars, buses, taxis, emergency vehicles)

## Method
1. **Road network:** download UB roads and traffic signals from OpenStreetMap
   (`scripts/fetch_ub_osm.py`).
2. **Congestion snapshots:** record travel times on fixed routes at fixed hours
   (07–10, 12–14, 17–20) for at least 2 weeks. Sources to evaluate:
   public map traffic layers, our own GPS drives, bus GPS if it can be obtained.
3. **Field checks:** short counts at 5–10 suspected hotspots (vehicles per 15 min,
   queue length, signal cycle with a stopwatch).
4. **Official sources:** ask city traffic authorities for signal timing plans,
   traffic counts, vehicle registration numbers. Log every request in `requests.md`.
5. **Rank hotspots** by delay × volume → `hotspots-ranked.csv`.

## Deliverable
- `problem-report.md`: maps + charts of where/when/how bad
- `hotspots-ranked.csv`: top hotspots for Stage 2
- Go / no-go decision for Stage 2

## Exit criteria
- [ ] Road network + signals mapped
- [ ] ≥ 2 weeks of travel-time data on fixed routes
- [ ] Top 20 hotspots ranked with measured delay
- [ ] Hypotheses (see `hypotheses.md`) marked supported / not supported
