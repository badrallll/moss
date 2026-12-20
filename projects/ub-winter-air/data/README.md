# Data sources (002)

`raw/` is not in git. Status checked 2026-12-20.

| Source | What | Access | Status |
|---|---|---|---|
| OpenAQ (openaq.org) | Station PM2.5/PM10 history, worldwide | Free API, needs a free key | To check: which UB stations and years it holds |
| agaar.mn (national air quality agency) | Official UB station readings | Website | Did not answer from our test machine; to check by hand |
| US Embassy Ulaanbaatar monitor (AirNow / State Dept) | Hourly PM2.5 since ~2015 | Historical CSV downloads | Old page moved; find current download location |
| IQAir / AirVisual | Station + sensor readings | Website; API terms restrict reuse | Use for checking only, not to republish |
| Weather (temperature, wind, inversion) | Hourly weather for UB | Open-Meteo / NOAA ISD | To check |
| 1212.mn (National Statistics Office) | Ger households, heating type, by khoroo | Open tables | To check |

## Literature to read first
- World Bank / ESMAP, *Impact of Improved Stoves on Indoor Air Quality in Ulaanbaatar*.
- Lodoysamba & Pemberton-Pigott, *Mitigation of Ulaanbaatar City's Air Pollution* (stove
  ignition phase as the main PM source).
- Studies comparing 2019 vs 2020 indoor air after the raw coal ban.
- Guttikunda et al., SIM-air source apportionment for UB.
