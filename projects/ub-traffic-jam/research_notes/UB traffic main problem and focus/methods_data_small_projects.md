# Focus, measure of success, tools and available data for a very small volunteer traffic project in Ulaanbaatar (UB)

Notes for the report writer. Every web source was checked on 2026-12-23 unless a bullet says otherwise. "(extract)" means only the search-result text was read, not the whole page. FHWA pages were read as Internet Archive copies, because the live FHWA sites did not answer from here; the links go to the live address. Only public pages were used: no login, no call to any bus or traffic data endpoint, no bulk collection. Points marked "own" are my reasoning or arithmetic, not a source.

**Short answer.** (1) Simulating a corridor with no field data is not the right main activity now. The main guidelines put the problem statement, the decision-maker and field data before the model, and they do not allow comparing options before calibration is accepted. (2) Measure first, by phone, at one or two stops on Peace Avenue: bus regularity and wait, people left behind, and people moved per lane. (3) No open feed of UB buses or road speeds was found, but the data exist and were already given to a university, so a written request is the legal route. (4) The small groups that changed a street or a service used one simple number and one clear request, and had an ally with power to act. I saw no simulation in any of these accounts. (5) The timing is good: on 8 December 2026 a City Council working group reported bunching, long waits and cars blocking stops, and the bus department is changing route M:1 this winter to cut waits (section 2).

## 1. UB bus and road-speed data that exists today

### Takeaway
No open, licensed, machine-readable feed of UB bus positions or road speeds was found. The data exist inside city systems and were given out at least twice (one month of bus GPS data to a university, a keyed arrival API to a private campaign). The legal way is a written request under the 2021 public information law, plus own counts and OpenStreetMap.

### Cited Findings

**Overview (all checked 2026-12-23)**

| Source | What it contains | Reachable? | Terms of use | Automatic and legal to collect? |
|---|---|---|---|---|
| UBCard (official app) | Live buses, route search, fare account | Yes | No public API and no reuse terms found | No, ask first |
| UB Smart Bus (old official app) | Live buses, arrivals | Store page yes; the city said it goes out of use on 1 Dec 2026 | No reuse terms found | No |
| Hamuga iMap app and "ETA API" (ICT Group JSC) | Live buses with speed, load and arrival time; traffic cameras; jams | App page yes; hamuga.mn says "coming soon" | Key issued by the company; terms not public | Only with a key and written terms |
| ubtraffic.mn (Traffic Control Centre) | Live road-condition map, cameras, parking | Yes | Service policy of 2024-08-21; no reuse licence | No, ask first |
| opendata.gov.mn | 100 datasets listed; vehicle registrations; nothing on buses or speeds | Yes | Mostly CC0 or CC BY | Yes, by download; robots.txt disallows /api/ |
| Google Maps transit | UB routes, stops, times | Yes | No copying, no bulk use | No |
| GTFS feed | None listed for Mongolia | – | – | – |
| OpenStreetMap | 16 route numbers, about half of the stops, bus-lane tags, signals | Yes | ODbL (attribution, share-alike) | Yes |
| Wikiroutes | 106 bus and 9 trolleybus routes | Yes | "All rights reserved" | No |
| Moovit | No evidence of UB coverage | Country page empty | – | – |
| Road and transport ministry monthly statistics | Monthly passengers on capital public transport, city total only | PDF yes | None stated | Yes, a few PDFs by hand |
| Public Transport Policy Department (НТБГ), on request | GTFS for 126 routes and 1,348 stops, one month of bus GPS (given to a university) | On request | Permission needed | Yes, by written request |

**Official real-time bus apps**
- UBCard shows real-time buses and route search. Version 1.1.44 is dated 15 December; the US store shows 1.9 of 5 from 34 ratings — [App Store](https://apps.apple.com/us/app/ubc%D0%B0rd/id6480404534). Its site answers but has no robots.txt, API page or reuse terms that I could find — [ubcard.mn](https://ubcard.mn/).
- The city's Public Transport Policy Department (НТБГ) said the older UB Smart Bus app would be taken out of use from 1 December 2026. More than 990,000 people use UBCard, which was introduced in May 2026 — [ikon.mn, 27 Nov 2026](https://ikon.mn/n/3ry9).
- From 1 December 2026 buses are monitored through the new e-payment and management system, with real-time positions. More than 1,180 buses run on weekdays. The department admits that UBCard sometimes fails; its hotline is 7004-4040 — [ikon.mn, 12 Nov 2026](https://ikon.mn/n/3rn0).
- The UB Smart Bus page still shows its last version of 20 February 2025, 3.0 of 5 from about 1,400 ratings, and a warning that the server may give no data — [App Store](https://apps.apple.com/mn/app/ub-smart-bus/id1076088335).
- **Conflict:** an independent developer's README of 14 December 2026, after the shutdown date, still claims live positions "across all 140 UB routes" by connecting directly to the UB Smart Bus server — [GitHub](https://github.com/obattogtokh/ub-bus-tracker). It names no licence and no permission. I did not test it.

**Who holds the data**
- The city raised its share in Ulaanbaatar Smart Card LLC, the smart-card operator, from 24 % to 79 %; 1,161 buses were in service — [ikon.mn, 29 Jan 2026](https://ikon.mn/n/3l2h).
- JICA (2022): a Korean-owned company managed all smart-card information, "not all information is shared with UB City", and so the city could not get user numbers or delay status by route (p. 3-20). The report also says that GPS, IC-card and camera information "are not used for bus planning" — [JICA](https://openjicareport.jica.go.jp/pdf/12367587.pdf).
- **Partly contradicted by ESCAP (2022), p. 45-46:** the bus management system "collects and processes bus operation data and disseminates it to the Public Transport Department of Ulaanbaatar, operators, bus companies, and drivers", including intervals between buses — [ESCAP](https://repository.unescap.org/bitstream/handle/20.500.12870/6299/ESCAP-2022-RP-Planning-safe-sustainable-resilient-and-inclusive-public-transport-in-Ulaanbaatar.pdf?sequence=1). Both predate the 2026 change of ownership and system.

**Proof that the data can be given out**
- Researchers at the Mongolian University of Science and Technology (MUST) and a Korean university used GTFS data for 126 routes and 1,348 stops and one month of bus GPS data from local agencies. The data are available from the authors with permission of the public transport policy office — [Electronics 2025, 14(8):1693](https://www.mdpi.com/2079-9292/14/8/1693).
- The World Bank built a GTFS feed from authority data in 2024 and re-ran it with real operating speeds — [World Bank note](https://documents1.worldbank.org/curated/en/099121824023021701/text/P178172-2a6a4a5f-cba8-442b-a8ed-e6b2d4965a1c.txt). I found no public copy of that feed.
- An ADB/WRI team used one day (4 September 2018) of smart-card and GPS data: 638,975 trips by 271,056 passengers — [ADB slides](https://events.development.asia/sites/default/files/materials/2018/12/201812-using-smart-card-and-gps-transit-policy-making-ulaanbaatar.pdf).
- A public code repository for a bus-stop screen (campaign of 16-29 December 2026 at one Peace Avenue stop, used by ten routes) names a Hamuga "ETA API" with arrivals and GPS. It needs a key issued by Hamuga, and the example settings tell users to poll every 15-30 seconds and not under 10 — [GitHub](https://github.com/Kanze89/unitel-bus-stop-display). I did not call it.
- The Hamuga iMap app (seller ICT Group JSC) shows live buses with time to the next stop, speed and load, arrival times at stops, and road cameras; version 1.1.0 came out about 18 December 2026 — [App Store](https://apps.apple.com/ca/app/hamuga-imap/id6670161614).

**Routes, stops and timetables**
- Mobility Database, a world catalogue of GTFS feeds: 8,206 feeds listed, none for Mongolia and none whose area covers UB (own count in the public list) — [feeds_v2.csv](https://files.mobilitydatabase.org/feeds_v2.csv).
- UB routes, stops and times came onto Google Maps in 2023. One account credits a foreign student volunteer with four friends, more than two months of work and public information; the city department contacted them afterwards — [unread.today, 25 Apr 2023](https://unread.today/c/techworm-aleksandr). **Conflict:** another account credits Public Transport Department data covering 97 of 107 routes — [ikon.mn, 12 Apr 2023](https://ikon.mn/n/2u37).
- A National University of Mongolia paper says Mongolian agencies do not follow the GTFS standard — [NUM journal, 2023](https://journal.num.edu.mn/EAS/article/download/4231/5295/11345).
- OpenStreetMap, own count in a local extract of 14 December 2026: 888 stop or platform points (704 with a name, 488 edited in 2026) and 36 UB route relations, 30 of them with geometry, covering 16 route numbers. That is about 12 % of the 137 routes the city counted in December 2026. Peace Avenue bus-lane tags were edited in July 2026. Licence — [OpenStreetMap copyright](https://www.openstreetmap.org/copyright).
- Wikiroutes lists 106 bus and 9 trolleybus routes but reserves all rights — [Wikiroutes](https://wikiroutes.info/en/ulaanbaatar/catalog).
- **Newest official totals:** 137 routes, 1,335 stops, 1,197 buses on weekdays and 1,031 at weekends, run by 5 state-owned and 12 private operators — [ikon.mn, 8 Dec 2026](https://ikon.mn/n/3s69).
- **Other sources give other totals:** 107 routes (ikon, 2023), 126 routes and 1,348 stops (Electronics, 2025), 140 routes (developer README, Dec 2026), 1,169 stops of which 242 (20.7 %) have proper facilities (ESCAP, 2022). Use one source and say which.
- **The official app is not accurate enough to measure with:** a City Council working group found that bus positions in the app did not match reality — [ikon.mn, 8 Dec 2026](https://ikon.mn/n/3s69).

**Road speed and traffic**
- ubtraffic.mn, run by the city's Traffic Control Centre (ЗХУТ), shows a live road-condition map, camera views and parking — [App Store page](https://apps.apple.com/us/app/ubtraffic-mn/id1278189850). Its service policy (2024-08-21) limits access to Mongolia (4.1) and use to what the policy allows (6.5). It has no reuse licence and says nothing about automatic access; how speeds are measured is not stated — [policy](https://ubtraffic.mn/services/ubtraffic-app).
- JICA measured speeds with a GPS device on three routes of about 15-16 km, on a few days in 2020 and 2021: peak averages 7.2-14.9 km/h, with no significant difference between summer and winter (p. 3-41) — [JICA](https://openjicareport.jica.go.jp/pdf/12367587.pdf). The date labels in its table look inconsistent.
- opendata.gov.mn: the catalogue file lists 100 datasets from 12 bodies (95 CC0, 2 CC BY, 3 non-commercial). None covers buses or traffic speeds. The transport ministry's vehicle registrations were updated on 2026-12-22 — [dataset](https://opendata.gov.mn/database/28/10008). The file may be capped, because the sitemap lists 167 pages.
- The transport ministry's monthly PDF gives a city total only: 129.1 million passengers on capital public transport in January-November 2023, against 128.9 million a year earlier — [ministry statistics, Nov 2023](https://mrt.gov.mn/up/news/BodlogoTululvlult/Statistic/Statistic%2011%20sar_2023.12.07.pdf).
- No DNS record: data.ub.gov.mn, opendata.ub.gov.mn, geoportal.ub.gov.mn, gis.ub.gov.mn, opendata.1212.mn. No HTTPS answer: transport.ub.gov.mn, map.ub.gov.mn, nsdi.gov.mn. 1212.mn answers, but I did not search its tables (own check, 2026-12-23).

**The legal route: Law on Transparency of Public Information (17 December 2021)** — all articles from [legalinfo.mn](https://legalinfo.mn/mn/detail?lawId=16390263044601)
- It covers legal entities owned by the state or a local government or with their participation (6.1.2), and bodies doing state functions by law or contract (6.1.3).
- Information not listed as restricted or closed counts as open (7.2). Asking for open information needs no reason (14.1.2), and extra demands on the request are forbidden (13.9).
- A written or electronic request must give name, address, phone, content and wanted form (13.4), and an electronic one must allow the sender to be identified (13.6).
- Answer at once if possible, otherwise within 5 working days (15.6); this can be extended by up to 10 working days (15.7). Electronic copies are free unless another law says otherwise (16.3).
- Anyone may ask that information be turned into open data (14.1.7). Anonymised data may be published for research, among other purposes (12.1). A fee is possible for data not on the official list (12.8).
- Complaints go to the higher body or a court (14.1.6), or to the National Human Rights Commission (14.2).

### Inferences
- The project's one request so far went to ЗХУТ on 22 December 2026 (signal timings, junction counts, speed history, camera permission). By the law's clock an answer falls due around 29-30 December 2026, or about 13-14 January 2027 if extended (own calculation; holidays not checked).
- The more useful request has not been sent: to НТБГ and Ulaanbaatar Smart Card LLC, for one month of bus GPS or stop-arrival times on Peace Avenue routes, planned intervals, and boardings by route and hour, without card numbers. The MUST paper is the precedent. The 79 % city share suggests the company is covered by article 6.1.2 (my reading, not legal advice).
- MUST may be the fastest partner, because its researchers already cleaned about 1,600 stop names and hold the data with permission.
- Do not build on the reverse-engineered UB Smart Bus server. It has no licence or permission, the official app was due to be withdrawn, and such a feed can be cut overnight (see the Seoul case in section 4).
- OpenStreetMap is the only UB transport source found that can be used, stored and republished today without asking.

### Gaps
- Not confirmed whether the old UB Smart Bus service really stopped on 1 December 2026.
- Hamuga's API terms, price and conditions are not public. How ubtraffic.mn measures speed is unknown.
- 1212.mn tables, Transitland's Mongolia page (403) and Moovit's UB status were not settled.
- No legal advice was taken on reuse of app data.

## 2. What one or two people with a phone can measure, and how to compute it

### Takeaway
One person at one stop, writing down the route and time of every bus, can compute the real wait and the irregularity. With the planned interval they can also compute excess wait time. London measured it this way from 1977, with staff at the roadside. A second person can add people per bus, people left behind and people moved per lane. One two-hour session is a pilot; about 80 gaps per route and direction, or four such sessions, give a usable wait figure.

### Cited Findings

**Excess wait time (EWT)**
- Formulas: scheduled wait SWT = Σ(SH²) ÷ (2 × ΣSH); actual wait AWT = Σ(OH²) ÷ (2 × ΣOH); **EWT = AWT − SWT**. SH is a scheduled and OH an observed gap between buses. It is used for frequent routes, 5 or more buses an hour. TfL's worked example: SWT 5.83, AWT 6.60, EWT 0.77 minutes — [TfL, QSI explained](https://foi.tfl.gov.uk/FOI-0143-2122/QSI%20Statistics%20Explained%20v2.0%2009.12.13.pdf).
- The UK government template gives the same method: at 6 buses an hour, squared gaps halved total 1,089 over 176 minutes, so AWT 6.19, SWT 5.00 and EWT 1.19 minutes — [DfT template](https://assets.publishing.service.gov.uk/media/5a7f3f5940f0b62305b85fb7/measurement-template.pdf).
- The London measure started in 1977 with survey staff noting bus times at stops. Automatic data replaced roadside observers only from April 2011. It has fed operator contracts since 2001/02. The smallest unit of calculation is one hour, at one point, in one direction, on one route — [TfL, QSI explained](https://foi.tfl.gov.uk/FOI-0143-2122/QSI%20Statistics%20Explained%20v2.0%2009.12.13.pdf).
- TfL's plain reason: "It is more important to the passenger that a bus turns up regularly even if there have been cuts in the number of buses running." — [same document](https://foi.tfl.gov.uk/FOI-0143-2122/QSI%20Statistics%20Explained%20v2.0%2009.12.13.pdf).
- Scale for comparison: London's network EWT was 0.95 minutes in 2019/20 and 1.15 in 2022/23 — [TfL FOI table](https://foi.tfl.gov.uk/FOI-3002-2324/FOI-3002-2324%20EWT%20Performance%202019-20%20P01%20-%202023-24%20P08.pdf).
- The method assumes riders arrive at random. Studies put the limit at gaps of about 7-8 minutes (Stuttgart, Manchester) or up to 12 minutes (London, Leeds off-peak; 5 minutes at peak in Leeds) — [City University London and TfL paper, 2015](https://openaccess.city.ac.uk/id/eprint/6257/1/TRB%202015%20-%20Analysing%20passenger%20arrival%20rates%20and%20waiting%20time%20at%20bus%20stops%20-%20final.pdf).

**Headway regularity**
- Coefficient of variation = standard deviation of the headway deviations ÷ mean scheduled headway. Levels: A 0.00-0.21 "like clockwork"; B 0.22-0.30; C 0.31-0.39; D 0.40-0.52; E 0.53-0.74; F above 0.75, "Most vehicles bunched" — [WIT Press paper quoting the US Transit Capacity manual, 2003 edition](https://www.witpress.com/Secure/elibrary/papers/UT11/UT11019FU1.pdf).

**People per bus and people left behind**
- A "point check" is one checker who notes the load on board and the time of each bus at a stop. A "ride check" is a checker on the bus who notes people getting on and off and the running time — [MIT transit course, lecture 2](https://ocw.mit.edu/courses/1-258j-public-transportation-systems-spring-2017/4d04ad16ef3386085a60b88f4640c1c3_MIT1_258JS17_lec02.pdf).
- Buses to check for an average load, at 90 % confidence: n = 3.24 × v² ÷ d² (v = variation, d = accepted error; valid above 11 buses). Default v for the peak is 0.35 when buses carry 35 or more people and 0.50 when they carry fewer — [same lecture](https://ocw.mit.edu/courses/1-258j-public-transportation-systems-spring-2017/4d04ad16ef3386085a60b88f4640c1c3_MIT1_258JS17_lec02.pdf). By that formula (own arithmetic), full buses need 40 checks for ±10 % or 18 for ±15 %; emptier buses need 81 or 36.
- People left behind have been counted by hand: in Boston three observers each counted the people still on the platform after the doors closed, in the afternoon peak on two weekdays. Judgement was needed, because some people choose to wait for a later train — [Transportation Research Part C, 2020](https://doi.org/10.1016/j.trc.2020.102727).
- Scale: a model of Pittsburgh's ten busiest bus routes estimates that about 1 % of riders were left at stops over a year, and up to 8 % at rush hour. The authors had no field counts to check it — [arXiv 2208.06372](https://ar5iv.arxiv.org/html/2208.06372).

**Person delay and people moved**
- Person delay (person-hours) = (actual − free-flow or speed-limit travel time, in minutes) × vehicles × people per vehicle ÷ 60 — [Texas A&M Transportation Institute, ch. 5](https://mobility.tamu.edu/wp-content/uploads/2012/10/TTI-2005-2-ch5.pdf).
- People moved can be counted for each mode, or estimated as vehicles × average occupancy by vehicle type — [same chapter](https://mobility.tamu.edu/wp-content/uploads/2012/10/TTI-2005-2-ch5.pdf).
- Counting people in cars from the roadside: note only vehicles you can see clearly; 100-200 vehicles a session is treated as enough; 20 minutes of counting and 10 of rest still gives valid data. To be within ±0.05 people per car at 90 % confidence takes about 6 days if days are alike and 19 if they are not. Back seats and children are easily missed, and it works only in daylight — [FHWA occupancy methods report, 1997](https://www.fhwa.dot.gov/ohim/veh-occ.pdf).
- The US city-transport body NACTO treats total person movement and capacity as primary measures for transit streets — [NACTO](https://nacto.org/publication/transit-street-design-guide/transit-system-strategies/performance-measures/measure-the-whole-street) (extract).

**Travel-time runs**
- The manual method needs a driver and a passenger noting the time at checkpoints. Runs needed: n = (t × c.v. ÷ e)², where c.v. is the variation between runs and e the accepted error — [FHWA Travel Time Handbook, ch. 3](https://www.fhwa.dot.gov/ohim/handbook/chap3.pdf).
- For streets with more than 6 signals a mile (c.v. 15 %): 9 runs for 90 % confidence and ±10 % error, 12 runs for 95 % and ±10 %, 37 runs for 95 % and ±5 %. Agencies typically do "3 to 6 runs per route", which the handbook says is at or below its lowest accuracy. Runs should be spread over several weekdays — [same chapter, table 3-4](https://www.fhwa.dot.gov/ohim/handbook/chap3.pdf).

**Access to jobs (not a phone measure)**
- It counts the jobs reachable within a set time, and needs a timetable feed, job locations and population. For UB the World Bank found that average 60-minute job access at 8 am falls from 44.85 % by timetable to 16.98 % at real operating speeds. 78.7 % of residents live within 500 m of a stop — [World Bank note, 2024](https://documents1.worldbank.org/curated/en/099121824023021701/text/P178172-2a6a4a5f-cba8-442b-a8ed-e6b2d4965a1c.txt).

**UB values to compare with**
- Peace Avenue carries 30.6 % of all bus passengers, on 280 buses and 20-30 routes. Average bus speed is 14.8 km/h or below against an intended 18, and private cars use the bus lane in congestion, "making it impossible to meet priority lane goals" — [ESCAP 2022, p. 37-38](https://repository.unescap.org/bitstream/handle/20.500.12870/6299/ESCAP-2022-RP-Planning-safe-sustainable-resilient-and-inclusive-public-transport-in-Ulaanbaatar.pdf?sequence=1).
- "Waiting time" by bus type, 2017 to 2021, in minutes: large city bus 8.2 to 12; trolleybus 9.7 to 16; medium city bus 13.3 to 31; large suburban bus 28.1 to 62; average 19.6 to 28.7 — [ESCAP 2022, table 18](https://repository.unescap.org/bitstream/handle/20.500.12870/6299/ESCAP-2022-RP-Planning-safe-sustainable-resilient-and-inclusive-public-transport-in-Ulaanbaatar.pdf?sequence=1). **Caution:** the report does not say how this was measured; it may be the planned interval and not the wait.
- **City Council working group, 8 December 2026:** four teams of three people checked 80 situations as passengers. They found bunching at peak, longer waits on some routes, a need for short-turn buses, and private cars blocking bus stops. The report of it gives no wait figures. The same article says riders wait long at −20 °C and below, and that arriving buses are too full to board — [ikon.mn](https://ikon.mn/n/3s69).
- **Route M:1** (Tavan Shar to Officers' Palace) is the most used route. НТБГ plans to start some M:1 buses from seven stops along the way, not only from Tavan Shar, to cut waits. The reporter adds that riders should be asked whether such changes work — [ikon.mn, 9 Dec 2026](https://ikon.mn/n/3s74).
- НТБГ blames waits on icy roads and crashes: 19 crashes on 7 December, with long waits on M:1, M:3, Ch:7 and Ch:15 — [ikon.mn, 8 Dec 2026](https://ikon.mn/n/3s6v).
- Around 17:00 on Peace Avenue, riders of M:1, 57 and 58 often cannot board the first bus — [ikon.mn, 18 Mar 2026](https://ikon.mn/n/3m3v).
- One day of GPS data in 2018 already showed bunching and long waits on route 3 — [ADB slides](https://events.development.asia/sites/default/files/materials/2018/12/201812-using-smart-card-and-gps-transit-policy-making-ulaanbaatar.pdf).

### Inferences

**What to write down and how to compute it (own summary of the sources above)**

| Measure | What you note | How to compute | People | Smallest useful sample |
|---|---|---|---|---|
| Actual wait (AWT) | Route and time (to 10 s) of every bus at one stop | Σ gap² ÷ (2 × Σ gap), per route and direction | 1 | About 80 gaps for ±15 % (own simulation, below) |
| Regularity | Same list | Standard deviation of gaps ÷ mean gap | 1 | Same |
| Excess wait (EWT) | Same list plus the planned interval | AWT − planned interval ÷ 2 | 1 | Same |
| People left behind | People who tried to board and could not, per bus and route | Left behind ÷ (boarded + left behind); extra wait = left behind × next gap | 1-2 | No standard found; every bus in several peak sessions |
| People per bus | Load class of each bus (for example empty, seated, standing, full) | Class × average people in that class, checked by riding | 1-2 | 18 full buses for ±15 %, 40 for ±10 % (MIT formula) |
| People moved per lane | Vehicles by type in 15-minute blocks; occupants of a sample of cars | Σ vehicles × people per vehicle, per lane and hour | 2 | 100-200 cars a session, about 6 days (FHWA) |
| Bus run time | Own GPS log or clock times at fixed stops while riding | Median and slowest tenth of runs | 1 | 9-12 runs for ±10 % (FHWA) |
| Person delay | Run time, a night or free-flow time, people counts | (Actual − free-flow minutes) × people ÷ 60 | 2 | As for its parts |

- **Sample size for waits (own simulation, independent gaps, 90 % range):** with irregularity 0.6, 20 gaps give AWT within about ±25 %, 40 within ±19 %, 80 within ±14 %, 160 within ±10 %. With irregularity 0.4, 40 gaps already give ±11 %. So 20 gaps, about one two-hour peak at a 6-minute interval, is only a pilot. Aim for about 80 gaps per route, direction and period, which is four such sessions. Real days differ from each other, so spread them over several weekdays.
- **Worked example (own):** at a planned 6-minute interval, SWT is 3.0 minutes. With irregularity 0.6, AWT is 4.1 and EWT is 1.1 minutes. AWT = (mean gap ÷ 2) × (1 + irregularity²).
- At a UB stop many routes share the kerb, so "people still standing there" is not the same as "left behind". Count only people who go to the door and do not get on. This is the main difference from the Boston method.
- **A ready-made test:** M:1 is being changed now. Counting M:1 gaps and people left behind at one or two Peace Avenue stops before and after each change would answer the question the city and the press are asking. If the change has already started, compare stops or weeks and say so.
- AWT and regularity need no timetable. Use them first, because reliable planned intervals for UB routes were not found.
- EWT fits the frequent Peace Avenue routes. For suburban routes with 45-62 minutes between buses, record late or missing buses instead. Many riders now watch live positions in an app, so random arrival is a weaker assumption in UB than in 1977 London.
- Best headline for the public: "minutes lost waiting" and "people left on the pavement" at one named stop. Best number for officials: people per hour in the bus lane against people per hour in a car lane.
- Notes, times and counts made by the observer carry no third-party licence. Avoid filming faces or number plates.

### Gaps
- The third-edition (2013) thresholds for regularity were not checked.
- UB planned intervals by route, and typical car occupancy in UB, were not found. The start date of the M:1 change was not given.
- No standard sample size for people left behind at bus stops was found.
- The full report of the City Council working group was not found, only the news article.

## 3. What the guidelines say about the problem, the data and uncalibrated models

### Takeaway
US, UK and Australian guidance agree on the order: problem and decision-maker, then field data, then a calibrated and accepted base model, then options. An uncalibrated model can help to learn, to find coding errors and to plan counts. It should not rank options, give effect sizes or support signal and design decisions.

### Cited Findings

**Define the problem first (FHWA, 2019)**
- Objectives must answer: "What is the system performance problem being addressed?", what the alternatives and hypotheses are, and "Who are the intended decision makers for analytical results?" The statement should be no more than about 50-75 words. "Try to avoid broad, all-encompassing study objectives." — [FHWA 2019, ch. 1](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter1.htm).
- Test for a performance measure: "Can the performance measure be observed using field data?", can the model produce it, and does it separate the alternatives? "If the answer to any of these questions is no, then the performance measure should not be used." — [ch. 1](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter1.htm).
- If the available data do not support the objectives, go back and redefine the objectives and scope — [ch. 2](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter2.htm).

**When not to use microsimulation**
- "Do not use microsimulation analysis when it is not appropriate." and "Do not use microsimulation if sufficient budget or schedule (time to conduct) are not available. A rushed or under-resourced analysis can result in faulty conclusions and lead to a loss of credibility…" — [FHWA 2019, introduction](https://ops.fhwa.dot.gov/publications/fhwahop18036/introduction.htm).
- Microsimulation models "should only be used when sufficient resources can be made available and less data-intensive approaches cannot yield satisfactory results." The example corridor study took 800-1,200 staff hours and 15 months — [ch. 1](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter1.htm).
- Austroads training material: micro models are "Finest resolution, but data intensive"; for a bus lane on an arterial road its suggested answer is a mesoscopic (middle-detail) model — [Austroads module 6-4](https://austroads.gov.au/__data/assets/pdf_file/0026/392066/Module_6-4_Traffic_Modelling.pdf).

**Uncalibrated models**
- "without calibration, the analyst has no assurance that the model will function as an accurate predictor…" and of software defaults: "These default parameters do not represent a calibrated model." — [FHWA 2019, ch. 5](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter5.htm).
- "The alternatives analysis cannot be started until the calibrated model has been reviewed and accepted." — [ch. 1](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter1.htm). "Failure to calibrate a model sufficiently can lead to erroneous alternatives analysis…" — [introduction](https://ops.fhwa.dot.gov/publications/fhwahop18036/introduction.htm).
- Large differences between random seeds can mean coding errors or gridlock. "The results from an unstable model run should not be used for calibration or alternatives analysis." — [ch. 5](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter5.htm).
- "Attempting to calibrate a model to a synthetic day created by the averaging together of multiple days is not recommended." — [ch. 5](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter5.htm).
- Canberra: "Regardless of the modeller's abilities, it is not possible to properly calibrate a base model if data quality is poor." The base model must be approved before options are tested — [ACT guidelines](https://www.cityservices.act.gov.au/__data/assets/pdf_file/0009/1539576/ACT-Traffic-Microsimulation-Modelling-Guidelines_TCCS.pdf).
- **The UK is softer than FHWA:** "a model that fails to meet to some degree the validation standards may be usable for certain applications", and meeting the guidelines does not by itself make a model fit for purpose. The test is "can robust conclusions be drawn from the model outputs?" — [UK TAG M3.1, May 2026, section 3.2](https://assets.publishing.service.gov.uk/media/6a033d074fb0713aa63ea802/tag-m3-1-highway-assignment-modelling.pdf).
- SUMO's own tutorial: default values "often have to be re-adapted so as to be valid", so calibration "is a crucial step in preparing a traffic simulation scenario" — [SUMO docs](https://sumo.dlr.de/docs/Tutorials/Calibration/San_Pablo_Dam.html).
- A 2026 working paper tested SUMO with default driver settings and only the demand calibrated, on a small motorway case. The speed error was about 40 %, against about 5 % for the best method tested — [arXiv 2608.19642](https://arxiv.org/pdf/2608.19642). Not peer reviewed, and a motorway, not a street with signals.

**Minimum data for a credible corridor model**
- Counts at key places for the whole period in blocks of 15 minutes or less; at least one bottleneck with its throughput; travel times by day at 15-minute intervals on the main road and one alternative path — [FHWA 2019, ch. 2](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter2.htm).
- Also midblock and turning counts, signal data, queues and origin-destination data — [ACT guidelines](https://www.cityservices.act.gov.au/__data/assets/pdf_file/0009/1539576/ACT-Traffic-Microsimulation-Modelling-Guidelines_TCCS.pdf). For buses: routes, schedule and dwell time — [Austroads module 6-4](https://austroads.gov.au/__data/assets/pdf_file/0026/392066/Module_6-4_Traffic_Modelling.pdf).
- UK microsimulation annex: calibration and validation are "two separate exercises" on two independent datasets; "Journey times should be considered as the key metric", within 15 % and within 60 seconds; at least 10 runs to start with; choosing convenient seeds "is not an acceptable approach" — [TAG M3.1, appendix C](https://assets.publishing.service.gov.uk/media/6a033d074fb0713aa63ea802/tag-m3-1-highway-assignment-modelling.pdf).

**Where the common targets come from**
- Flows within 15 % (700-2,700 vehicles an hour), GEH under 5, and journey times within 15 % (or 1 minute), each in more than 85 % of cases: this is the Wisconsin example table in the **2004** edition — [FHWA 2004, section 5](https://ops.fhwa.dot.gov/trafficanalysistools/tat_vol3/sect5.htm). The 2019 edition uses other tests, based on how much real days vary — [FHWA 2019, ch. 5](https://ops.fhwa.dot.gov/publications/fhwahop18036/chapter5.htm).

### Inferences
- **Fit with this project (from its own files):** no field counts yet, no signal timings, and no named decision-maker who agreed to use the result. By FHWA's order the project is still at steps 1-2, before modelling.
- Three warning signs in its Peace Avenue model, from the project's own `peace-ave-calibration.md`: in step 1 the same demand gave 16, 28 or 51 minutes depending on the seed; after the error fixes of 18 December, full demand still gridlocks both model versions; and the target times are "typical" values from a Google-based service, which is an averaged day.
- The project already labels its results "Model comparison, not a forecast" and says demand is not calibrated. But `SOLUTION-MAP.md` still ranks packages and gives effects such as −27 % delay. FHWA's order would not allow that ranking yet, so these numbers should be removed or marked "illustration, not a result".
- The 15 % and GEH targets come from the 2004 edition. The project's `calibration-literature.md` item 6 was corrected on this point on 2026-12-23.

| An uncalibrated model may be used to | It should not be used to |
|---|---|
| Learn the tool and the corridor | Rank or choose options |
| Find coding and network errors | Publish effect sizes or benefits |
| See which input matters most, and so what to count first | Set signal timings or street designs |
| Show an idea, clearly labelled as an illustration | Persuade officials or the media |

(The table is my reading; the guidelines do not print such a list.)
- A cheaper first tool answers the main question: a spreadsheet comparing people per hour in the bus lane and in a car lane, using own counts. If a model is needed later, start with one junction.

### Gaps
- The full Austroads Guide and the current New South Wales guide were not read (only a training module and a superseded note).
- No guideline was found that is written for volunteers.

## 4. Small open or citizen projects: what worked and what did not

### Takeaway
Small groups changed a street or a service when they measured one simple thing, asked for one clear change and had an ally who could decide. Mapping projects worked when a large user (a ministry, Google) took the result over. Projects that only built an app or a dataset often faded, because nobody was paid or required to keep the data current or to use it. Nearly all causal claims below come from the projects or cities themselves.

### Cited Findings

**Overview**

| Project | Measured | People and time | Who acted | Result |
|---|---|---|---|---|
| Leuven street (Belgium) | Car speeds with one window sensor | One household and a residents' group; months | City | Speeding fell from 48 % to 8 % of cars |
| Seattle Route 8 | A walk against the bus | Two founders plus allies; about 3 years | New mayor | Bus lane, faster buses |
| New York Bus Turnaround | Report card for each route from open bus data | Four groups with staff; about 2 years | Transit agency | Bus action plan |
| Nairobi Digital Matatus | Routes and stops by phone | Universities and students; about 2 years | Ministry, Google | Official paper map, open data |
| Bangkok bus stop signs | Unclear signs; made prototypes | About 10 volunteer designers; about 1 month for 100 signs | City traffic department | City paid for more signs |
| UB on Google Maps | Routes, stops, times | 5 people; over 2 months | Google; the department called later | UB buses in Google Maps |

**Led to a change**
- **Leuven.** A residents' group used one sensor in one home and one member who liked data. 47.85 % of cars drove over 30 km/h. They posted short summaries and tagged city politicians. The city put up a speed sign (May 2020, down to 36.27 %) and then a speed bump (November 2020, down to 8.02 %) — [POLIS](https://www.polisnetwork.eu/news/leuven-citizens-ensure-speed-compliance-with-the-help-of-low-cost-traffic-counting-senso/).
- **Seattle.** In July 2025 more than 200 people walked half a mile in about 16 minutes while the bus took 22 — [The Urbanist](https://www.theurbanist.org/bus-advocates-race-route-8-to-bolster-case-for-improvements/). In August 2025 the city still refused a bus lane, citing "severe traffic congestion" — [city blog](https://sdotblog.seattle.gov/2025/08/28/route-8-updates-supporting-reliable-travel/). A candidate who had joined the walk became mayor and ordered the change in January 2026 — [executive order](https://wilson.seattle.gov/wp-content/uploads/sites/43/2026/01/Executive-Order-202601-Denny-Way-Transit-Infrastructure.pdf). After the lane opened in August 2026, on-time arrivals reached 82 % in October, the best in seven years, and eastbound times improved by up to 28 % — [KOMO, 14 Dec 2026](https://komonews.com/news/local/denny-way-bus-lane-championed-by-seattle-mayor-sees-major-route-8-improvements-public-transit-road-traffic-commute-parking-katie-wilson-sdot-rush-hour-rider-time-speed-delay-closure).
- **New York.** Four groups published route report cards from open bus data in July 2016 — [amNY](https://www.amny.com/nyc-transit/bus-turnaround-campaign-launched-to-save-nyc-s-buses-a-system-in-crisis-1-12069355/). The agency's April 2018 plan "takes many cues from the policy prescriptions advocates first laid out two years ago" — [Streetsblog](https://nyc.streetsblog.org/2018/04/23/mta-promises-a-bus-action-plan-we-can-believe-in). These groups had paid staff and open data.
- **Nairobi.** University teams and students rode matatus with phones and published 135 routes as open data and a paper map in January 2014. The ministry "claimed it as their own"; workshops with owners, drivers and officials came first — [MIT Atlas](https://atlasofpopulartransport.mit.edu/nairobi).
- **Bangkok.** A volunteer group made prototypes and then 100 signs in about a month with the city traffic department in 2017 — [art4d](https://art4d.com/2017/10/thank-you). The city later paid for hundreds more — [The Thaiger](https://thethaiger.com/news/bangkok/bangkok-rolls-out-new-user-friendly-bus-stop-signs).
- **UB itself.** Five volunteers put the bus network on Google Maps in just over two months — [unread.today](https://unread.today/c/techworm-aleksandr) (see the conflict in section 1).

**Open bus-tracking analyses: influence likely, cause not proven**
- **Chicago.** About 17 or more volunteers compared the public tracker with the timetable every five minutes from 2022 — [Chi Hack Night](https://chihacknight.org/projects/2022/11/11/ghost-buses). The agency began publishing cancelled buses in 2025, "after years of rider complaints" — [Chicago Tribune via Yahoo](https://www.yahoo.com/news/articles/ghost-buses-may-no-longer-232500561.html). The article does not credit the volunteers.
- **Boston.** A volunteer group ran a slow-zone tracker before the agency had one, and "It has been pushing for such transparency from the MBTA" — [Cambridge Day, Feb 2023](https://www.cambridgeday.com/2023/02/24/mbta-posts-a-dashboard-showing-safety-orders-called-change-from-the-previous-administration/).
- **Astana.** One student saved one day of bus positions for 50 routes (about 320,000 records) and found an average interval of 22 minutes, up to 40 at the edges. They found the feed by inspecting the app's traffic and admit a double-counting error — [Astana Hub blog](https://astanahub.com/ru/blog/testim-api-prilozheniia-astrabus-ili-naskolko-obychno-opazdyvaiut-avtobusy-stolitsy). No effect on the city was found.

**A warning about unofficial feeds**
- **Seoul, December 2009.** One 17-year-old student's bus app reached about 10,000 downloads a day. Gyeonggi Province cut the data on 11 December as unauthorised use. After public protest it was restored on 17 December with an apology — [NewDaily](https://www.newdaily.co.kr/site/data/html/2009/12/22/2009122200023.html).

**Failed or had little effect**
- **FixMyTransport (UK, 2011-2015).** More than 10,000 issues reported and up to 250,000 visitors a month, but it closed because "the technical resource required to keep the transport data current" had not been foreseen — [mySociety](https://www.mysociety.org/2015/01/29/fixmytransport-needs-a-new-owner/).
- **Cochabamba (Bolivia).** Four years of student mapping, more than 750 routes, an app and an award, yet "The state, they say, lacks both the will and the capacity to absorb this knowledge into urban policy" — [MIT Atlas](https://atlasofpopulartransport.mit.edu/cochabamba). The Trufi app still helps riders — [OSM wiki](https://wiki.openstreetmap.org/wiki/Trufi_App).
- **Manila.** Government and World Bank mapping with students gave open data and a large app contest — [MIT Atlas](https://atlasofpopulartransport.mit.edu/manila). But the public feed's service dates end in June 2020 — [Transitland](https://www.transit.land/feeds/f-wdw-manila). **Conflict:** the Atlas says the data are still updated.
- **App contests.** Only 35 % of 2011 contest entries were verifiably still working a year later — [HuffPost](https://www.huffpost.com/entry/lessons-learned-3-require_b_5824298).
- **Street Bump (Boston).** Phone reports of potholes came mainly from areas with more smartphones, so the data were skewed — [Next City](https://nextcity.org/daily/entry/big-data-good-bad-help-disadvantaged-communities). The city still claims 1,250 repairs — [Boston](https://www.boston.gov/departments/new-urban-mechanics/street-bump).
- **UB's own large projects.** A 2025 paper says bus rapid transit, light rail and the cable car stalled because of political instability, hasty planning, the debt ceiling, poor coordination and a "lack of advocacy coalitions" — [Future Transportation 2025, 5(4):144](https://www.mdpi.com/2673-7590/5/4/144).

### Inferences
- What the street and service cases share: one place or one grade per route; a number a passer-by understands; one request; a named person who can say yes; good timing (an election, a new system). Leuven also repeated the same measure after each change, which is what made the result visible.
- UB has good timing now: a new bus system since December 2026, a card operator that the city controls, a City Council working group that is already looking at waits and blocked stops, and a department that is changing M:1. The working group and НТБГ are the natural "named decision-makers" that FHWA asks for.
- Simulation played no part in any case I found. The sample is small and was chosen for this question, so this does not prove that simulation is useless.
- Biggest risk for this project: building maps, models or apps that nobody asked for and that one volunteer must keep current.
- A size that fits one or two people (own suggestion): one stop pair on Peace Avenue, four weeks of counts, one page of results, one request (for example keeping cars out of the bus lane on that stretch), then repeat the same counts.

### Gaps
- No independent evaluation was found for Leuven, Nairobi or Bangkok.
- No example was found of a citizen bus campaign that changed a bus lane in Mongolia.

## 5. Travel-time sources: UB coverage and storage

### Takeaway
Google and Mapbox cover Mongolia with traffic-based times, but Google does not allow storing them, and I could not confirm that Mapbox does. TomTom and HERE do not list Mongolia for traffic. The only travel times the project can surely store and publish are its own runs or officially released data.

### Cited Findings

| Provider | UB or Mongolia traffic coverage | Free quota | May results be stored? |
|---|---|---|---|
| Google | Yes | 10,000 basic or 5,000 traffic-aware matrix elements a month | No for travel times |
| TomTom | Not listed | 20,000 routing and 2,500 matrix requests a month | Not relevant without coverage |
| HERE | Not listed | Up to 2,500 matrix requests in the free band | Terms page did not load |
| Mapbox | Yes | 100,000 directions requests and 100,000 matrix elements a month | Not confirmed; probably not |
| Yandex | Not confirmed | Not checked | No, without written permission |
| 2GIS | No evidence of UB | Not checked | Not checked |

- **Google coverage:** Mongolia is listed for the traffic layer and directions — [coverage page](https://developers.google.com/maps/coverage.md).
- **Google platform terms** (changed 26 August 2026), 3.2.3: no pre-fetching, indexing, storing, resharing or rehosting of content, no bulk download of directions or distance-matrix results, no use to train or validate models — [terms](https://cloud.google.com/maps-platform/terms). The service terms (16 December 2026) allow temporary caching only of coordinates, for 30 days — [service terms](https://cloud.google.com/maps-platform/terms/maps-service-terms).
- **Google consumer terms** (27 January 2026): users may not copy the content unless the permissions page or the law, including "fair use", allows it, and may not mass download or create bulk feeds — [terms](https://www.google.com/help/terms_maps/).
- **Google free quota:** 10,000 basic and 5,000 traffic-aware elements a month, then $5 and $10 per 1,000 — [pricing](https://developers.google.com/maps/billing-and-pricing/pricing) (extract).
- **TomTom:** Mongolia is not listed, and "If a market is missing…it is not currently supported" — [coverage](https://docs.tomtom.com/traffic-api/documentation/product-information/market-coverage). Quota — [pricing](https://docs.tomtom.com/pricing).
- **HERE:** the traffic coverage list, updated about 1 December 2026, does not include Mongolia — [coverage](https://docs.here.com/traffic-api/docs/traffic-coverage-information). Quota — [pricing](https://developer.here.com/pricing).
- **Mapbox:** Mongolia is listed where travel times use "both real-time and typical traffic data" — [docs](https://docs.mapbox.com/help/dive-deeper/directions/). Quota — [pricing](https://www.mapbox.com/pricing). The terms license use only inside "Licensed Applications" and require data to be destroyed when the agreement ends — [terms](https://www.mapbox.com/legal/tos). A third party says caching, storing and exporting are prohibited — [gotime](https://gotime.readthedocs.io/en/latest/compliance.html) (not verified at Mapbox).
- **Yandex** (terms of 25 November 2026), 5.7: personal, non-commercial use only; copying, processing or distributing needs written permission — [terms](https://yandex.com/legal/maps_termsofuse/en/).
- **2GIS:** country lists do not include Mongolia — [Wikipedia](https://en.wikipedia.org/wiki/2GIS).
- **GrabMaps** has mapped Mongolia with a local app since October 2025, but no public traffic feed was found — [Grab](https://www.grab.com/sg/press/others/grabmaps-to-map-mongolia-with-tino-super-app-in-first-countrywide-mapmaking-partnership-outside-southeast-asia/).

### Inferences
- The project's `data/observed/peace-ave-traveltimes.csv` holds times from a Google-based directions service. It is tracked in the project's git repository, and `data/README.md` says the terms were not yet checked. Storing and publishing these times looks contrary to Google's terms, and using them to calibrate a model is a further risk (my reading, not legal advice). Safer: take the file out of the repository and replace it with own timed runs.
- Looking at Google Maps on screen to choose where and when to measure is fine. The stored number should be the project's own.
- Own runs are cheap: 9-12 runs for one direction and period give about ±10 % by the FHWA table in section 2, if UB times vary no more than the US streets behind it.

### Gaps
- Mapbox product terms, HERE terms, and Yandex or 2GIS traffic coverage in UB were not confirmed.

## 6. Other open traffic or bus models and data sets for UB

### Takeaway
No open, calibrated traffic model and no open bus dataset for UB was found. The most useful existing work is MUST's junction study with published counts and signal plan, MUST's bus GPS dataset (on request), and one open-source tool that counts vehicles from video.

### Cited Findings
- **MUST junction study (2025).** VISSIM model of one junction between Engels Street and Dund Gol Road. Manual counts on one day, 3 December 2024, in three periods; one approach carried 2,351 vehicles an hour, of which 33.4 % made U-turns and 23.1 % turned left. The best timing plan gave 3,747 against 3,435 vehicles and 157.2 against 177.7 seconds of delay. Turn counts and the 200-second signal plan are printed in the paper — [EASTS 16, PP4056](https://www.jstage.jst.go.jp/article/easts/16/0/16_PP4056/_pdf/-char/en). Limits: one day, calibrated for the baseline only, checked mainly by asking 30 drivers, no data or code link.
- **MUST bus GPS study (2025).** One month of bus GPS data and GTFS for 126 routes; available on request with the public transport office's permission — [Electronics 14(8):1693](https://www.mdpi.com/2079-9292/14/8/1693).
- **ub-traffic-vision-sim (2026, MIT licence).** Counts vehicles in camera video and feeds SUMO for the "Зүүн дөрвөн зам" junction. It rests on one 5-minute sample; 88 % of counts matched. It claims that delay falls by about half with adaptive signals, but says its findings are "indicative, not a traffic-engineering study". It leaves out the camera-collection code to respect the source's terms — [GitHub](https://github.com/Syren0914/ub-traffic-vision-sim). Reusable: the counting pipeline, with own video.
- **PTCC_RBAC_dashboard (2026, no licence).** A demonstration control-centre dashboard with 1,100 simulated buses that puts regularity first — [GitHub](https://github.com/Charliefirewall/PTCC_RBAC_dashboard). Not real data.
- **Unofficial bus trackers (December 2026, no licence)** exist, such as [ub-bus-tracker](https://github.com/obattogtokh/ub-bus-tracker). See the warning in section 1.
- **Congestion map study (2026).** Researchers read congestion from Google's "typical traffic" layer: 119 hourly maps, 54,498 segments, about 170 km, worst around 18:00 — [ISDE slides](https://digitalearth-isde.org/uploadfile/2026/0917/20260917120645848.pdf). The data are not shared, and the Google-terms question in section 5 applies.
- **Peace Avenue bus lane, before and after.** A 2013 paper claims that the Sapporo to East junction trip fell from an hour or more to within 30 minutes after the lane opened in August 2012 — [EASTS 2013, P275](https://easts.info/on-line/proceedings/vol9/PDF/P275.pdf). **Weak evidence:** no method is given, and number-plate limits began in the same month.
- Code searches for a UB GTFS or MATSim project returned nothing, and no UB bus or traffic dataset was found on Zenodo (own searches, 2026-12-23).
- For comparison, Astana has an open dataset of real bus travel times for three routes, July-September 2024 — [Data 2025, 10(8):119](https://ideas.repec.org/a/gam/jdataj/v10y2025i8p119-d1707743.html).

### Inferences
- The project would not repeat anyone's work by publishing open, repeated stop counts for UB. That gap is real, small enough for volunteers, and useful to MUST, НТБГ and riders.
- If SUMO continues as a side activity, the MUST junction is the best first case, because counts and signal plan are already printed. The model could be checked against published numbers before any new claim.

### Gaps
- University theses in Mongolian that are not online could not be checked.
- The MUST authors' conditions for sharing data are not known in detail.
