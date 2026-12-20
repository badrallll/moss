# 002 — UB winter air pollution

**Status:** Stage 1 — Understand · started 2026-12-20

## Problem
Every winter Ulaanbaatar's air is among the worst of any capital city. Most studies name
coal burned in ger-district stoves as the main source, with traffic, power plants, and the
valley's cold-air inversions trapping it. Raw coal was banned in May 2019 and replaced with
refined briquettes, but there is no open, reproducible answer to the simple questions:
**how bad is it now, where, when, and what has actually helped?**

## Plan

### Stage 1 — Understand the problem → [01-understand](01-understand/)
Collect every open PM2.5 record for UB, clean it, and measure: by year, month, hour and
station; days above WHO and Mongolian limits; the winter 2018/19 (before the ban) vs later
winters, corrected for temperature and wind.
**Gate:** an open dataset of at least 5 winters with a clear before/after picture and a map
of the worst areas and hours. If the open data is too thin, start our own sensor network
first (see Stage 2).

### Stage 2 — Research each source and district → [02-research](02-research/)
One file per source (ger stoves, traffic, power plants, dust, inversions) and per worst
district: what share it causes, when, and why.
Possible community part: low-cost PM2.5 sensors at volunteers' homes in ger and apartment
areas (cost and sensor choice to be studied; low-cost sensors need correcting against a
reference station).
**Gate:** every main source has an evidence-backed share range.

### Stage 3 — Solutions and simulation → [03-solution-simulation](03-solution-simulation/)
Test options with a simple dispersion / box model of the valley: fuel type, stove ignition
method (studies report most PM comes from lighting the stove), home insulation,
connecting homes to district heating or electric heating with night tariffs, and the
traffic share (link to [001 traffic](../ub-traffic-jam/)).
**Deliverable:** cost per tonne of PM2.5 avoided for each option, with ranges.

## Link to 001
Traffic jams add exhaust exactly where people walk. Once Stage 1 has station data, compare
roadside and ger-area stations to estimate the traffic share.

## Data
Sources and their status: [data/README.md](data/README.md).
