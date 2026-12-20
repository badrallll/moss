# Hotspot satellite images

Source: Esri World Imagery (Vantor "Vivid Mosaic Metro", satellite LG02), captured **Tue 2026-04-07**, native resolution 0.34 m.
Imagery © Esri, Vantor. Used here for non-commercial research notes.

- `<ID>-wide.jpg`: 560 × 560 m around the junction (≈0.47 m/px), north up.
- `<ID>-close.jpg`: 240 × 240 m (≈0.20 m/px, upsampled from 0.34 m), north up.
- Centres are the SUMO junction coordinates (`output/corridor-v2/base.net.xml`), not the `hotspots.csv` points (J05 and J01 differ, see the hotspot notes).

One snapshot, probably morning (shadows fall north-west). It shows a single moment, not an average.
Re-fetch: Esri `World_Imagery/MapServer/export` with `bbox` in EPSG:4326, `size=1200,1200`.
