# Hotspots: satellite check (2026-12-20)

One satellite image per hotspot (Esri World Imagery, Vantor, March–April 2026; J06 is from 2025), read by eye: queues, bus stops, geometry. **One snapshot each, not an average.** Each note has a *now vs after fix* picture: the right side is a concept to test in SUMO, not a result.

Yellow box junctions are reported to have been painted in 2026, after these images. Current street photos are welcome (see the repo issues).

| ID | Hotspot | Image date | Load in image | Picture |
|---|---|---|---|---|
| [J01](J01.md) | East 4-way intersection (Зүүн 4 зам) | 2026-04-07 | heavy | [now vs after](img/J01-now-vs-after.jpg) |
| [J02](J02.md) | Bayanburd intersection (Баянбүрд) | 2026-03-26 | light ⚠ | point misses the place, see note |
| J03 | No. 17 intersection (17-р уулзвар) | – | no coordinates yet | – |
| [J04](J04.md) | Sapporo intersection (Саппоро) | 2026-03-26 | heavy | [now vs after](img/J04-now-vs-after.jpg) |
| [J05](J05.md) | West 4-way intersection (Баруун 4 зам) | 2026-04-07 | heavy | [now vs after](img/J05-now-vs-after.jpg) |
| [J06](J06.md) | Officers' Palace intersection (Офицерын уулзвар) | 2025-03-18 | heavy | [now vs after](img/J06-now-vs-after.jpg) |
| [J07](J07.md) | Monos intersection (Моносын уулзвар) | 2026-03-26 | heavy (WB) | [now vs after](img/J07-now-vs-after.jpg) |
| J08 | Mechanical Engineering & Transport School intersection (Механик инженер тээврийн сургуулийн уулзвар) | – | no coordinates yet | – |
| [J09](J09.md) | Peace Bridge (Энхтайвны гүүр) | 2026-04-07 | heavy | [now vs after](img/J09-now-vs-after.jpg) |
| [J10](J10.md) | Narny Bridge (Нарны гүүр) | 2026-04-07 | heavy | [now vs after](img/J10-now-vs-after.jpg) |
| J11 | Gurvaljin Bridge (Гурвалжингийн гүүр) | – | no coordinates yet | – |
| [J12](J12.md) | Chinggis Ave near Yarmag (Яармаг) | 2026-03-26 | light ⚠ | point misses the place, see note |
| [J13](J13.md) | Sukhbaatar Sq. SW corner / Central Post Office (Сүхбаатарын талбай баруун урд булан (Төв шуудан)) | 2026-04-07 | heavy | [now vs after](img/J13-now-vs-after.jpg) |
| [J14](J14.md) | Wrestling Palace junction (Бөхийн өргөө) | 2026-04-07 | heavy | [now vs after](img/J14-now-vs-after.jpg) |
| [J15](J15.md) | 25th Pharmacy junction (25-р эмийн сан) | 2026-03-26 | heavy | [now vs after](img/J15-now-vs-after.jpg) |
| [J16](J16.md) | Sukhbaatar Sq. SE corner (Сүхбаатарын талбай зүүн урд булан) | 2026-04-07 | heavy | [now vs after](img/J16-now-vs-after.jpg) |
| [J17](J17.md) | Sukhbaatar Sq. NE corner (Сүхбаатарын талбай зүүн хойд булан) | 2026-04-07 | heavy | [now vs after](img/J17-now-vs-after.jpg) |
| [J18](J18.md) | Sukhbaatar Sq. NW corner (Сүхбаатарын талбай баруун хойд булан) | 2026-04-07 | heavy | [now vs after](img/J18-now-vs-after.jpg) |
| [J19](J19.md) | Sukhbaatar Sq. east side (Сүхбаатарын талбай зүүн тал) | 2026-04-07 | moderate | [now vs after](img/J19-now-vs-after.jpg) |

⚠ J02 and J12: the point in `hotspots.csv` is not on the real junction or road; it needs moving before the images mean anything.

Main findings so far:
- **Buses stopping right before the stop line** take a lane at J13, J14, J01 (and J04 far side). Moving stops past the junction is cheap; tested in the [what-if study](../../03-solution-simulation/whatif-v2.md): no clear effect yet with a simplified bus model.
- **Short links between signals spill back**: J13↔J16 and J18→J17 on Sukhbaatar Square, J05 to the junction 250 m south.
- **Some queues start elsewhere**: J07 (head of queue further west), J10 (bottleneck 215 m south of the bridge).
- **Route points in `data/observed/peace-ave-traveltimes.csv`** start ≈205 m east of J05 and end ≈160 m west of J01, so travel times skip both end junctions.

Images © Esri, Vantor. Rebuild pictures: `uv run --with pillow python3 scripts/make_hotspot_before_after.py`.
