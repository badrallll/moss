# What causes Ulaanbaatar's traffic jams — what existing studies say

Desk research, 2026-12-08, corrected 2026-12-23. Every claim links to its source; numbers are as
the source states them and are **not yet checked by MOSS**. Newer and wider: the
[December 2026 report](../reports/UB%20traffic%20main%20problem%20and%20focus.md). Where sources disagree it
is flagged. This is the starting point for Stage 1, not its result.

## How bad it is

| Measure | Value | Source |
|---|---|---|
| Average speed, 1998 → 2011 | 30–40 → 16–20 km/h | [World Bank 2021][wb21] |
| Average speed 2019 | 13 km/h on arterials, 9 km/h at peak | [World Bank 2021][wb21] |
| Worst days, late Oct 2026 | 3–5 km/h (slower than walking) | [Mongolia Weekly 2026][mw26] |
| One-way commute (6 big districts, 2023) | 57–68 min, ~20 % longer than 2011 | [World Bank 2026][wb26] |
| Bus speed in centre | < 10 km/h | [ADB 2025][adb25rrp] |

## Causes found in the literature

### 1. Car numbers grew far faster than roads (every source agrees)
- Registered vehicles in UB: **40,991 (2000) → 697,870 (2023)**, ×17. Road network
  **344.5 → 1,181.5 km (2000–2021)**, ×3.4. [ADB 2025][adb25ssa]
- Since 2010: vehicles **+9.5 %/year**, roads **+1.5 %/year** in [JICA 2022][jica22]. The statistics
  office table gives less: **+6.1 %/year for 2012–2025** and no growth in 2025
  ([data](../data/processed/ub-vehicles-nso.csv)), after the city limited new plates in 2024
  ([ikon 2026](https://ikon.mn/n/3leb)). Road density is less than half of a Japanese city with
  similar car numbers. [JICA 2022][jica22]
- Now **800,000+ registered, up to 450,000 on the road per day**; 74 % over 10 years old. [Mongolia Weekly 2026][mw26]
- The city's own claim: network supports **~84,000 vehicles** while **600,000+** use it daily. [MONTSAME 2025][montsame25] *(method not stated — treat as a rough claim)*

### 2. The road network was built for a much smaller city and is badly connected
- Trunk network comes from the **1975 master plan for 400–500k people**; population was 1.11 M in 2010 and 1.80 M in 2025. [JICA 2013][jica13], [NSO 2025][nso25]
- Network is **sparse, disconnected, with no clear road hierarchy** (main, collector, local), so all traffic types mix. [World Bank 2021][wb21]
- **Missing east–west links**: Peace Avenue carries the corridor and is the most congested. [JICA 2022][jica22], [World Bank 2024][wb24]
- **Railway barrier**: only **4 overpasses + 2 level crossings** cross the railway; all overloaded. [JICA 2022][jica22]

### 3. One centre, long trips
- Government, offices, malls and services are concentrated inside the big ring road;
  commuters come in from the outer and ger districts. A city transport official called this
  **"the biggest cause"**. [Zindaa 2021][zindaa21], [legalinfo 2023][legal23]
- 2026 spatial regression: congestion rises with **closeness to the centre** (β 0.137) and
  **building density** (β 0.115). [Ganbaatar 2026][st26]
- ~60 % of residents live in ger areas, mostly on unpaved roads with poor bus access. [ADB 2025][adb25ssa], [UNESCAP 2021][escap21]

### 4. Junctions are poorly managed  ← most relevant to MOSS Stage 2
- **408 intersections, 154 of them (38 %) signalised** in 2022. The English report also says the
  opposite in two places, but the Mongolian version and two other passages of the English one say
  signalised. [JICA 2022 EN][jica22], [JICA 2022 MN][jica22mn] In November 2026 the city counted
  176 working signals ([ikon 2026](https://ikon.mn/n/3rq3)).
- **Many U-turns at intersections** cause congestion. [JICA 2022][jica22]
- Junction traffic management and safety facilities are **"insufficient and ineffective"**, causing delays and crashes. [World Bank 2021][wb21]
- JICA 2009 named three main factors: **road-user behaviour, weak control by police,
  inefficient use of junction engineering** (lanes, layout). [JICA 2009][jica09]

### 5. Parked cars take road space
- No parking plans in apartment districts; cars park on the roadway and sidewalks, worst
  in the centre. [JICA 2022][jica22], [World Bank 2021][wb21]

### 6. Weak public transport pushes people into cars
- 1,152 buses on 133 routes (2025) [ADB 2025][adb25rrp]; 1,197 buses on 137 routes in December 2026 ([ikon 2026](https://ikon.mn/n/3s69)).
- **How people travel (2022 survey of 15,000 households): 64 % of trips by car, 24 % by bus, 11 % on
  foot or by bicycle.** [legalinfo 2023][legal23] The often-quoted "over 60 % depend on buses"
  [Ganbaatar 2026][st26] is an old figure, from about 2007–2011. "56 % car, 24 % bus" is the mayor's
  figure for trips to work and school ([ikon 2026](https://ikon.mn/n/3q8v)).
- Buses share the jam. A first bus rapid transit line now has an approved loan, but in the north of
  the city: Peace Avenue was taken out of the study when a metro was announced there in 2023, and
  that metro is now stalled. [ADB 2025](https://www.adb.org/sites/default/files/project-documents/55279/55279-001-iee-en_3.pdf), [ikon 2026](https://ikon.mn/n/3riz)
  The same November 2026 article says high-capacity buses will run on three routes in 2027, Peace Avenue among them;
  we found no budget or design for it.
- Bus GPS/smart-card data is held by the card operator and **not fully shared with the city**. [JICA 2022][jica22]

### 7. Behaviour and enforcement
- Rule violations, unpaid fines, weak policing. [JICA 2022][jica22], [ADB 2025][adb25rrp]

### 8. School start times
- Named the **second biggest cause** by a city transport official; September jams jump when
  schools open. [Zindaa 2021][zindaa21], [ubn.mn 2023][ubn23]

### 9. Road condition
- Deterioration from heavy traffic, maintenance funding gaps, **flooding**. [ADB 2025][adb25rrp]

## What has been tried, and the effect

| Measure | Effect reported | Source |
|---|---|---|
| Weekday plate-number restriction (permanent) | ~20 % fewer cars on working days | [UNESCAP 2021][escap21] |
| Odd/even plates, 20 days, Aug–Sep 2023 | Congestion level 86–92 % → 52 % on workdays; cars −30 % | Traffic Control Centre via [ubn.mn 2023][ubn23] |
| Odd/even plates, one Monday in Aug 2022 against Aug 2021 | vehicles −46 %, speed 7–8 → 17–18 km/h | Traffic Control Centre via [shuud.mn 2022](https://www.shuud.mn/a/542815) |
| Bus-only first lane on Peace Ave, enforced since Aug 2025 | route M1 10.6 → 11.8 km/h (2024 → 2025); other city figures range from +2.7 % to about +50 %; waits 8–10 → 3–5 min claimed in August 2025, about 11 min on average in September 2026; no method published | [ikon 2025](https://ikon.mn/n/3jha), [ikon 2025](https://ikon.mn/n/3hd5), [gogo 2025](https://gogo.mn/r/0w1gkg), [dorgio 2026](https://dorgio.mn/p/162520) |
| Tuul expressway: **dropped** in 2026. Ring roads: studies only | the city had claimed −15 % and −40 % congestion | [ikon 2026](https://ikon.mn/n/3rhi), [ikon 2026](https://ikon.mn/n/3riz), [MONTSAME 2025][montsame25] |
| Planned: smart signals at 176 junctions, more buses | — | [Mongolia Weekly 2026][mw26] |
| Cable car (4.2 km): built, not yet open. Metro (19.4 km): stalled | — | [ikon 2026](https://ikon.mn/n/3sb3), [ikon 2026](https://ikon.mn/n/3riz) |

## What this means for MOSS

1. **The problem is clearly visible** — every source agrees, with measured speeds. Stage 1's
   job is now *where and when exactly*, not *whether*.
2. **The big causes (1–3) are structural** and need years and billions. **Causes 4–5
   (junctions, U-turns, parking, signals) are cheap and local**, so MOSS can help there. Since
   2026-12-23 the aim is narrower: keep buses moving on Peace Avenue, and measure it in people's
   minutes ([README](../README.md)).
3. **Gap we can fill:** a 2026 study says there is *"limited analysis of where and when
   traffic congestion occurs in Ulaanbaatar"* and *"absence of integrated and predictive
   modelling"*. [Ganbaatar 2026][st26] — open, junction-level data + SUMO model is that.
4. **Data to request:** JICA 2019 traffic survey counts; signal timing plans; the list of
   signalised junctions; Traffic Control Centre congestion index
   series; bus GPS data.

## Sources

[wb21]: https://documents1.worldbank.org/curated/en/910671624759336006/pdf/Mongolia-Ulaanbaatar-Sustainable-Urban-Transport-Project.pdf
[wb24]: https://documents1.worldbank.org/curated/en/099121824023041756/pdf/P178172-2901f145-db74-4267-a181-c2cf89b50d47.pdf
[wb26]: https://documents1.worldbank.org/curated/en/099738104072630625/pdf/IDU-899ceb58-b910-449f-a934-0aec1053f796.pdf
[adb25ssa]: https://www.adb.org/sites/default/files/linked-documents/55279-001-ssa.pdf
[adb25rrp]: https://www.adb.org/sites/default/files/project-documents/55279/55279-001-rrp-en.pdf
[jica09]: https://openjicareport.jica.go.jp/pdf/11937158_01.pdf
[jica13]: https://openjicareport.jica.go.jp/pdf/12119830_01.pdf
[jica22]: https://openjicareport.jica.go.jp/pdf/12367587.pdf
[jica22mn]: https://openjicareport.jica.go.jp/pdf/12367595.pdf
[escap21]: https://www.unescap.org/sites/default/d8files/knowledge-products/SUTIMobilityAssessmentReport_Ulaanbaatar.pdf
[st26]: https://digitalearth-isde.org/uploadfile/2026/0917/20260917120645848.pdf
[legal23]: https://legalinfo.mn/storage/uploads/process/202311/file_1698831459403624_160820225138612.pdf
[nso25]: https://www.1212.mn/uploads/1781267295273-Yearbook_2025.pdf
[zindaa21]: https://news.zindaa.mn/3txs
[ubn23]: https://ubn.mn/p/49365
[mw26]: https://www.mongoliaweekly.org/post/ulaanbaatar-traffic-at-walking-pace-as-mayor-wins-party-post
[montsame25]: https://montsame.mn/en/article/mpost-384114
[f24]: https://www.france24.com/en/live-news/20261001-cable-car-offers-small-hope-for-mongolia-s-gridlocked-capital

- World Bank (2021) Ulaanbaatar Sustainable Urban Transport Project — [wb21]
- World Bank (2024) UB Transport Infrastructure Investment Planning Guidelines — [wb24]
- World Bank (2026) Mongolia Economic Update — [wb26]
- ADB (2025) UB Transport Improvement Project 1: Sector Assessment — [adb25ssa]; Report and Recommendation — [adb25rrp]
- JICA (2009) City master plan study — [jica09]; (2013) Urban master plan implementation — [jica13]; (2022) Data collection study, EN — [jica22] / MN — [jica22mn]
- UNESCAP (2021; the cover says 2019) SUTI mobility assessment, Ulaanbaatar — [escap21]
- Ganbaatar, U. (2026) Spatio-temporal analysis of traffic congestion in UB — [st26]
- Legalinfo (2023) Draft law needs assessment on reducing UB congestion — [legal23]
- NSO (2025) Mongolian Statistical Yearbook — [nso25]
- News: Zindaa 2021 [zindaa21]; ubn.mn 2023 [ubn23]; Mongolia Weekly 2026 [mw26]; MONTSAME 2025 [montsame25]; France 24 2026 [f24]
