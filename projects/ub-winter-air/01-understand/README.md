# Stage 1 — Understand

**Questions**
1. How high is winter PM2.5 in UB, by year, month, hour and station?
2. How many days are above the WHO 24-h guideline (15 µg/m³) and the Mongolian standard?
3. Did winters after the May 2019 raw coal ban get cleaner, once cold and calm weather is
   taken into account?
4. Which areas and hours are worst?

**Method**
Download all open station data (see [../data/README.md](../data/README.md)), clean it
(remove gaps, sensor errors), join hourly weather, and compare winters with a simple
regression of PM2.5 on temperature, wind and year.

**Deliverable**
`01-understand/problem-report.md` with charts, and `data/processed/pm25-hourly.csv`.

**Exit criteria**
At least 5 winters of hourly data from at least 2 stations, and a before/after result with
a range, not a single number.
