# Data register

`raw/` is not in git (too large / licensing) — rebuild it with `scripts/`.
`processed/` holds small, shareable results.

| Dataset | Source | Date | License | Collected by | File |
|---|---|---|---|---|---|
| UB registered vehicles 2012–2025 | NSO via data.mn (table DT_NSO_1200_013V4) | 2026-12-08 | NSO public statistics (terms not yet checked) | manual download | processed/ub-vehicles-nso.csv |
| UB history milestones (speeds, roads, vehicles) | reports, one source URL per row | 2026-12-08 | per source | desk research | processed/ub-history-milestones.csv |
| UB road network + signals | OpenStreetMap (Overpass API) | 2026-12-08 | ODbL | scripts/fetch_ub_osm.py | raw/ub.osm (19 MB, 24,669 ways, 133 traffic-signal nodes ≈ 80 locations) |

## Known gaps

- **Traffic signals in OSM are incomplete.** 133 signal nodes ≈ 80 physical locations
  (2026-12-08). JICA 2022 reports 408 intersections, of which 154 are either signalised or
  unsignalised (EN and MN versions disagree). Either way OSM is missing signals; mapping
  them is an easy contribution (see CONTRIBUTING.md).
- **No signal timings.** SUMO assigns a default 90 s cycle to every signal until real plans
  are measured or obtained.
