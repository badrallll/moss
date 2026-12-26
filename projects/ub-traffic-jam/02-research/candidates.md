# Candidate hotspots — first list (2026-12-08)

![Hotspot map](../data/processed/ub-hotspots.png)

Seeded from published studies and city plans, **before** MOSS has its own measurements.
Full table: [`hotspots.csv`](hotspots.csv). Stage 1 speed data will confirm, re-rank or drop these.

## Ranked by calculated delay (JICA 2022 bottleneck survey)

| Rank | ID | Intersection | Delay per vehicle | Other evidence |
|---|---|---|---|---|
| 1 | J01 | **East 4-way** (Зүүн 4 зам) | **192 s** | Peace Ave; flyover designed 2013, never built |
| 2 | J02 | **Bayanburd** (Баянбүрд) | **185 s** | — |
| 3 | J03 | **No. 17 intersection** | **183 s** | location to confirm |
| 4 | J04 | **Sapporo** (Саппоро) | **161 s** | >70k veh/day; busiest of 12 junctions surveyed in 2009 (96k/day) |
| 5 | J05 | **West 4-way** (Баруун 4 зам) | **149 s** | >70k veh/day |

A wait of 150–190 s per vehicle means roughly **2–3 signal cycles** to get through. JICA worked these
out from counts, signal phases and road widths with the Highway Capacity Manual (p. 3-64); nobody
timed them on the street. They count vehicles, not people.

## Also named in studies or city plans

| ID | Place | Why |
|---|---|---|
| J06 | Officers' Palace (Офицерын уулзвар) | City flyover, phase 1 (design done 2026) |
| J07 | Monos (Моносын уулзвар) | City flyover, phase 1 |
| J08 | Mechanical Engineering & Transport School (Khan-Uul) | City flyover, phase 1 — location to confirm |
| J09 | Peace Bridge (Энхтайвны гүүр) | Railway crossing, >60k veh/day |
| J10 | Narny Bridge (Нарны гүүр) | Railway crossing, >60k veh/day |
| J11 | Gurvaljin Bridge (Гурвалжингийн гүүр) | Railway crossing — location to confirm |
| J12 | Chinggis Ave near Yarmag | >60k veh/day — exact section to confirm |
| J14–J15 | Wrestling Palace, 25th Pharmacy | Peace Ave junctions in UNESCAP volume/capacity table |

## Sukhbaatar Square ring — reported by a contributor (local knowledge)

![Sukhbaatar Square close-up](../data/processed/ub-hotspots-sukhbaatar-sq.png)

Every signalised junction around the square was reported as a major problem:

| ID | Corner | Streets | SUMO junction |
|---|---|---|---|
| J13 | South-west (Central Post Office) | Peace Ave × Sükhbaatar St / Chinggis Ave | `cluster_1270396026_2513512815` |
| J16 | South-east | Peace Ave × University St / Olympic St | `cluster_1054352912_3911981611` (15 incoming lanes) |
| J17 | North-east | Sambuu St × University St | `3913061711` |
| J18 | North-west | Sükhbaatar St × Sambuu St | `2496907426` |
| J19 | East side | Amar St × University St | `280742669` |

**Why this matters:** five signals on a ring only ~200–600 m per side (SW→SE ≈ 265 m,
SE→J19 ≈ 310 m, J19→NE ≈ 255 m, NE→NW ≈ 215 m). With short blocks, a queue at one corner
quickly backs up into the next — so the square should be **studied and simulated as one system**,
not five separate junctions. OSM also shows extra signals (likely pedestrian crossings) just
off the SW and SE corners on Peace Ave, adding more stops. J13 was already in UNESCAP's
Peace Ave volume table.

**First solution test:** [Sukhbaatar Square ring — engineering proposal](../03-solution-simulation/sukhbaatar-square-solution.md).

**To check in Stage 2:** signal cycle at each corner (are they coordinated?), queue lengths
between corners, government/ministry traffic and parking around the square, pedestrian crossing
phases.

Corridors: **Peace Avenue** (many bottlenecks, VCR > 3 "abnormal" in 2019) and **Ikh Toiruu north**
(80k veh/day) — both from JICA 2022 / World Bank 2024.

## What JICA found causes the delay at these junctions (2022)

- Signal timings **don't match traffic**; no "all-red" clearance phase, so cars stuck in the
  junction block the next phase; police often switch signals **by hand**.
- South of East 4-way: shoppers crossing on foot and **queues into mall car parks** block lanes.
- Many **U-turns** at intersections.

All three are cheap to change — and testable in SUMO before anyone touches the road.

## Known issues with this list

- Coordinates come from OSM place search (landmarks), then snapped to the nearest SUMO
  junction 40–220 m away. **Check each on a map** before field work.
- `signalised = no (in OSM)` only means OSM has no signal there — East/West 4-way etc. *do*
  have lights in reality where OSM is mapped; others may be missing from OSM.
- J03, J08, J11 need locations; J12 needs the exact road section.

## Sources

- **jica22** — JICA (2022) Data Collection Study, EN https://openjicareport.jica.go.jp/pdf/12367587.pdf · MN https://openjicareport.jica.go.jp/pdf/12367595.pdf
- **wb24** — World Bank (2024) UB Transport Infrastructure Investment Planning Guidelines, Fig. 36 https://documents1.worldbank.org/curated/en/099121824023041756/pdf/P178172-2901f145-db74-4267-a181-c2cf89b50d47.pdf
- **jica09s** — JICA (2009) UBMPS Appendix, intersection survey https://openjicareport.jica.go.jp/pdf/11937158_07.pdf
- **jica13m** — JICA (2013) UB Metro study, flyover projects https://openjicareport.jica.go.jp/pdf/12119848_01.pdf
- **jica13b** — JICA (2013) Ajilchin flyover study, bridge volumes https://openjicareport.jica.go.jp/pdf/12122024_01.pdf
- **escap21** — UNESCAP (2021) SUTI assessment, Table 1-16 https://www.unescap.org/sites/default/d8files/knowledge-products/SUTIMobilityAssessmentReport_Ulaanbaatar.pdf
- **mnb26** — MNB (2026-08-03) Five multi-level junctions https://www.mnb.mn/i/350058
