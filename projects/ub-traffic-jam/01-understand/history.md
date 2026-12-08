# UB traffic — historical data

![Vehicles vs speed](../data/processed/ub-history.png)

Data: [`ub-vehicles-nso.csv`](../data/processed/ub-vehicles-nso.csv) (official, NSO via data.mn, 2012–2025)
and [`ub-history-milestones.csv`](../data/processed/ub-history-milestones.csv) (one row per reported
figure, each with its source). Chart: `scripts/plot_history.py`.

## Timeline

| Year | What happened | Source |
|---|---|---|
| 1975 | Road master plan designed for **400–500k people** | JICA 2013 |
| 1998 | Average speed **30–40 km/h** | World Bank 2021 |
| 2000 | **41k** vehicles, **345 km** of roads | ADB 2025 |
| 2001–07 | Main-road speeds **~40 → 25–30 km/h**; city-centre traffic volume doubled (1998–2007) | JICA 2009 |
| 2009 | JICA: congestion "not so serious" yet (20–30 km/h on major roads) | JICA 2009 |
| 2011 | Average speed **16–20 km/h** | World Bank 2021 |
| 2012 | **368k** vehicles | NSO |
| 2019 | **13 km/h** on arterials, **9 km/h** at peak; 569k vehicles | World Bank 2021, NSO |
| 2021 | Roads **1,182 km** (×3.4 since 2000); 72 % of vehicles are passenger cars | ADB 2025, World Bank 2024 |
| 2023 | 20-day odd/even plate trial: congestion level **86–92 % → 52 %** on workdays | ubn.mn 2023 |
| 2024 | **797k** vehicles — biggest one-year jump in the series (+14 %) | NSO |
| 2025 | 796k vehicles, 1.80 M people (**443 vehicles per 1,000 people**) | NSO |
| 2026 | Worst days **3–5 km/h** (late October) | Mongolia Weekly 2026 |

## What the history shows

1. **Vehicles ×19 since 2000; roads ×3.4.** Speed fell by ~2/3 in 20 years.
2. **The jam is recent.** In 2009 JICA still judged congestion "not so serious". The collapse came
   2010–2019, when vehicles roughly tripled.
3. **2024 jump (+99k vehicles in one year)** — the largest in the series. Worth checking why
   (import policy? re-registration?), because it lines up with the record jams of 2025–26.
4. **2023 dip** (713k → 698k) and **2010 → 2012 gap** (168k → 368k) look like definition or
   de-registration changes, not real drops/jumps. **Verify with NSO before using the trend.**

## Data still missing

- Year-by-year **speed or congestion index** (Traffic Control Centre has one — the 2023 trial used it).
- **Road length** by year after 2021.
- TomTom / Google historical congestion for UB (TomTom index listed UB for 2021 per the
  Asian Transport Observatory profile — check if a series exists).
