# Similar cases — what other cities tried, with measured results

UB's situation (fast car growth, one centre, roads built for a smaller city, weak buses) is
common. Below: what other cities did and **what was measured**, then what it means for UB.
Figures are as reported by each source.

## 1. Plate-number driving restrictions (UB already uses this)

| City | Result | Source |
|---|---|---|
| **UB** 2023, 20-day odd/even | Congestion level 86–92 % → 52 %, cars −30 % | [ubn.mn][ubn23] |
| Jakarta odd/even (25 roads) | −3 % travel time in first month (−10 % weekends/PM peak); drivers shift departure times | [Transport Policy 2025][jkt25] |
| Bogotá *Pico y Placa* | Cut congestion at first, but households **bought extra (old, polluting) cars**; 2021 added a pay-to-opt-out fee | [World Bank 2022][bog22], [MIT CEEPR 2025][mit25] |
| Mexico City *Hoy No Circula* | **No measurable benefit**; more fuel use | [IDB 2020][idb20], [Davis 2008 via review][rev21] |
| Beijing (1 day/week) | Improved traffic in restricted hours, held over 5 years | [J. Cleaner Prod. 2018][bj18] |
| Review of 40 studies | 20 positive, 9 no/inverse effect, 11 mixed | [Transport Reviews 2021][rev21] |

**For UB:** good as a short emergency tool; long-term it pushes people to buy a second car.
Pair it with something that changes demand permanently.

## 2. Congestion pricing (charge to enter the centre)

| City | Result | Source |
|---|---|---|
| Singapore 1975 | Morning traffic into zone −76 % | [progress.org summary][prog26] |
| London 2003 | Entering traffic −18 %, congestion −30 %; drifted back by 2007 as road space was cut | [summary][mas26] |
| Stockholm 2006 | Cordon traffic −20–22 %, congestion −30–50 %; held 18–20 % lower 2008–11 | [summary][mas26] |
| Milan Area C | Entries −14.5 % (natural experiment) | [progress.org summary][prog26] |
| New York 2025 | Entries −11 % (73k fewer/day), river crossings up to +51 % faster, transit riders +7 %, but buses in the zone only +2.3 % faster ([NY Governor 2026][ny26]). Delays 25 % lower than expected without the charge, Jan–Apr 2025 ([RPA 2025](https://rpa.org/news/lab/congestion-pricing-getting-around-faster-all-around)) | both linked |

**For UB:** UB is **monocentric** — exactly the shape where a centre charge works best.
UB's road master plan already recommended a London-style zone with plate cameras ([UNESCAP 2021][escap21]).
Needs good buses first, or it is politically very hard.

## 3. Smarter traffic signals

| City / study | Result | Source |
|---|---|---|
| Pittsburgh *Surtrac* (9 junctions, adaptive AI) | Travel time −26 %, waiting −41 %, emissions −21 % | [CMU 2013][surtrac] |
| US FHWA review (SCOOT, SCATS, …) | Median travel time −5 to −12 %; stops −15 to −28 %; results mixed by site | [FHWA 2018][fhwa18] |
| Tashkent (36 corridors, 472 km smart signals) | Part of package that raised bus speed 18.7 → 24.1 km/h | [Kun.uz 2025][tash25] |

**For UB:** UB plans smart signals at **176 junctions** ([Mongolia Weekly][mw26]). Gains come
only if timings match real volumes — **cheapest fix to test first in our SUMO model**.

## 4. Bus priority / bus reform

| City | Result | Source |
|---|---|---|
| **Seoul 2004–2011** (median bus lanes, route reform, one fare card) | Bus speed 15.8 → 19.9 km/h, average of 20 median-lane corridors opened over those years; worst corridor 11 → 20 km/h ([Seoul Solution](https://www.seoulsolution.kr/en/content/6534)); riders 3.99 M → 4.7 M/day, 2004 → 2006, after the whole reform | [Development Asia][seoul] |
| Bogotá *TransMilenio* BRT | 1.4 M riders/day, trips 32 % (20 min) faster, crashes −90 % on corridors | [World Bank 2010][bogbrt] |
| **Almaty** (post-Soviet, similar climate) | Buses 25 km/h in bus lanes vs 15–17 km/h in traffic; BRT since 2018; 170 km of lanes planned | [UNESCAP 2024][alm24], [Almaty 2025][alm25] |
| **Bishkek** | Bus lanes 1.6–2× faster — but only 11.3 km, fragmented | [Bankwatch 2026][bish26] |
| **Tashkent** | Bus speed +29 % with 1,004 new buses + lanes; but World Bank found lanes gave "marginal" gains where **parking, weak enforcement, junction conflicts** blocked them | [Kun.uz 2025][tash25], [World Bank 2025][wbtash] |
| **Tbilisi** | Only 33 % of planned lanes built by 2022; fragmented lanes lose the benefit | [Bankwatch 2022][tbi22] |

**For UB:** most relevant cases (Almaty, Tashkent, Bishkek, Tbilisi are post-Soviet cities with
similar layouts). Lesson is consistent: **bus lanes work only if continuous and enforced
(no parked cars)** — which links straight back to UB's parking and junction problems.

## What to take into MOSS Stage 3 (scenarios to simulate)

| # | Scenario | Why (evidence) | Cost |
|---|---|---|---|
| S1 | Retime / coordinate signals on Peace Ave | Surtrac −26 %, FHWA −5–12 % | low |
| S2 | Ban U-turns / remove on-street parking at hotspots | JICA 2022 names both as UB causes | low |
| S3 | Continuous, enforced bus lane on Peace Ave | Seoul, Almaty; fails if fragmented (Tbilisi, Bishkek) | medium |
| S4 | Staggered school start times | UB official: 2nd biggest cause | low |
| S5 | Centre congestion charge | Stockholm, London, NYC; UB is monocentric | high (political) |
| S6 | Odd/even plates (compare with S1–S5) | UB 2023 −33 %; long-term second-car risk | low |

[ubn23]: https://ubn.mn/p/49365
[jkt25]: https://www.sciencedirect.com/science/article/abs/pii/S2213624X25000173
[bog22]: https://blogs.worldbank.org/en/transport/managing-transport-demand-and-traffic-congestion-what-can-we-learn-bogota
[mit25]: https://ceepr.mit.edu/wp-content/uploads/2025/02/MIT-CEEPR-WP-2025-04.pdf
[idb20]: https://www.iadb.org/en/blog/urban-development-and-housing/license-plate-based-driving-restrictions-programs-where-do-they-make-sense
[rev21]: https://www.tandfonline.com/doi/full/10.1080/01441647.2021.1998244
[bj18]: https://www.sciencedirect.com/science/article/pii/S0959652618324053
[prog26]: https://www.progress.org/wiki/congestion-pricing-reduces-traffic
[mas26]: https://maseconomics.com/congestion-pricing/
[ny26]: https://www.governor.ny.gov/news/less-traffic-better-transit-its-first-anniversary-governor-hochul-celebrates-transformational
[escap21]: https://www.unescap.org/sites/default/d8files/knowledge-products/SUTIMobilityAssessmentReport_Ulaanbaatar.pdf
[surtrac]: https://publications.ri.cmu.edu/storage/publications/pub_files/2013/1/13-0315.pdf
[fhwa18]: https://www.fhwa.dot.gov/publications/research/randt/evaluations/17007/17007.pdf
[tash25]: https://kun.uz/en/news/2025/10/08/transport-ministry-outlines-new-measures-to-reduce-traffic-congestion-in-tashkent
[mw26]: https://www.mongoliaweekly.org/post/ulaanbaatar-traffic-at-walking-pace-as-mayor-wins-party-post
[seoul]: https://development.asia/case-study/fixing-citys-broken-public-bus-service
[bogbrt]: https://documents1.worldbank.org/curated/en/100571468244175261/pdf/916790BRI0Box30nsit402301000Public0.pdf
[alm24]: https://repository.unescap.org/server/api/core/bitstreams/434611dc-1b0a-4fdd-aeea-d6e81d53632d/content
[alm25]: https://www.unescap.org/sites/default/d8files/event-documents/Session%204%20Zhanar%20Gabdullina%20Almaty%20Development%20Centre.pdf
[bish26]: https://bankwatch.org/wp-content/uploads/2026/04/More-buses-but-is-the-system-better_-Analysis-of-the-public-transport-network-in-Bishkek.pdf
[wbtash]: https://documents1.worldbank.org/curated/en/099010526101012841/pdf/P175950-70f22946-c712-4eaf-af11-2fa3e2dc19b0.pdf
[tbi22]: https://bankwatch.org/wp-content/uploads/2022/09/2022-09-29_Tbilisi-urban-public-transit-reform.pdf
