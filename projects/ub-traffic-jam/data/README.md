# Data register

`raw/` is not in git (too large / licensing) — rebuild it with `scripts/`.
`processed/` holds small, shareable results.

| Dataset | Source | Date | License | Collected by | File |
|---|---|---|---|---|---|
| UB registered vehicles 2012–2025 | NSO via data.mn (table DT_NSO_1200_013V4) | 2026-12-08 | NSO public statistics (terms not yet checked) | manual download | processed/ub-vehicles-nso.csv |
| UB history milestones (speeds, roads, vehicles) | reports, one source URL per row | 2026-12-08 | per source | desk research | processed/ub-history-milestones.csv |
| How often bus users say their bus comes (1,134 people) | World Bank, Pedestrian Environment Assessment, October 2024, question 31 (PDF page 93); survey 20 Nov – 9 Dec 2023 | 2026-12-23 | © World Bank; five figures quoted with the source | desk research | processed/ub-bus-frequency-survey.csv (picture: scripts/plot_people.py) |
| UB road network + signals | OpenStreetMap (Overpass API) | 2026-12-08 | ODbL | scripts/fetch_ub_osm.py | raw/ub.osm (19 MB, 24,669 ways, 133 traffic-signal nodes ≈ 80 locations) |
| Peace Ave travel times, West 4-way – East 4-way, at 03:00, 08:30 and 18:00 | Google-based directions service (firecrawl-maps): typical times for Mon 2026-12-14, not live measurements | 2026-12-11 | Google-derived (terms not yet checked) | desk research | observed/peace-ave-traveltimes.csv |
| UB buildings, schools, hospitals, markets, parking | OpenStreetMap (Geofabrik Mongolia extract) | 2026-12-14 | ODbL | scripts/fetch_ub_buildings.py | raw/ub-buildings.json (107 MB, 244,163 buildings) |
| Satellite images of 16 hotspots | Esri World Imagery (Vantor), taken March–April 2026; J06 on 2025-03-18 | 2026-12-20 | © Esri, Vantor; used for non-commercial research notes | desk research | [02-research/hotspots/img/](../02-research/hotspots/img/) |

Notes on these three:

- **Travel times:** only the eastbound rows are usable (see the `usable` column). The routes start
  about 205 m east of J05 and end about 160 m west of J01, so they miss the delay at both ends.
  **Open question (2026-12-23):** Google's [terms](https://cloud.google.com/maps-platform/terms) (3.2.3) do not let its customers store
  or republish map data. We got these 12 rows through another service, so it is not clear if this applies to us.
  Do not add more until this is decided; our own GPS runs would replace them.
- **Buildings:** only 3,783 (1.5 %) have a real height or number of floors in OSM. The rest are estimates.
- **Satellite images:** one snapshot per place, not an average. J03, J08 and J11 have no image yet;
  the J02 and J12 points miss the real place.

## Known gaps

- **Nothing about people.** We have no bus waits, no counts of people left behind and no people per vehicle newer
  than November 2011. This is the most important gap ([how to count](../01-understand/README.md#how-to-count-buses-at-a-stop)).
- **Traffic signals in OSM are incomplete.** 133 signal nodes ≈ 80 physical locations
  (2026-12-08). JICA 2022 reports 408 intersections, 154 of them signalised, and in November 2026 the
  city counted 176 working signals ([ikon](https://ikon.mn/n/3rq3)). So OSM is missing more than half; mapping
  them is an easy contribution (see CONTRIBUTING.md).
- **No signal timings.** SUMO assigns a default 90 s cycle to every signal until real plans
  are measured or obtained.
