# Peace Ave corridor: calibration log

Method: [calibration-literature.md](calibration-literature.md). First the global demand level,
then local fixes junction by junction, each with the observation behind it.

## Step 0: measured travel times (2026-12-11)

Source: typical travel times for Monday 2026-12-14 from a Google-based directions service
(firecrawl-maps), by route and departure time. These are the service's **typical**
estimates, not our own field runs. Raw data: [`data/observed/peace-ave-traveltimes.csv`](../data/observed/peace-ave-traveltimes.csv).

| Route (eastbound) | Length | 08:30 | 18:00 | 03:00 |
|---|---|---|---|---|
| R1 West 4-way (J05) → Central Post Office (J13) | 1.4 km | 8 min (5–14) | 10 min (7–16) | 4 min (2–6) |
| R2 Central Post Office (J13) → East 4-way (J01) | 1.9 km | 9 min (5–16) | 12 min (8–20) | 4 min (3–7) |
| R3 West 4-way → East 4-way | 3.3 km | 16 min (10–28) | 22 min (16–35) | 8 min (5–12) |

- The two halves add up to the whole corridor (08:30: 17 vs 16 min; 18:00: 22 vs 22 min).
- Peak speed 9–12 km/h, the same as the World Bank figure for UB arterials (9–13 km/h).
- The evening peak is worse than the morning peak.
- **Westbound is not usable yet.** The junction points lie on the eastbound side of the road, so
  westbound routes detour or make U-turns. Re-query with points on the westbound carriageway.

## Step 1: global demand level (2026-12-11)

`scripts/calibrate_corridor.py` adds probe cars (1 per minute per route) on the same routes
in the "today" model (fixed 90 s signals, box blocked). It keeps a share *f* of the corridor
study's demand (10,286 trips/h), then compares the probes' median travel time with the measurements.
Results: `results/calibration-demand-sweep.csv`.

| Demand | R1 (measured: 8 min) | R2 (measured: 9 min) | R3 (measured: 16 min) |
|---|---|---|---|
| near-empty (vs 03:00: 4 / 4 / 8 min) | 2.4 min | 3.6 min | 5.6 min |
| 3,051 trips/h | 5.7 | 3.4 | 10.2 |
| 4,109 trips/h | 7.4 (−8 %) | 6.3 (−31 %) | 18.7 (+17 %) |
| 5,133 trips/h | gridlock | gridlock | gridlock |

Three more random seeds near the best level (3,600–4,700 trips/h):

| Demand | R3 median across seeds | Probes on R2 that could not even enter |
|---|---|---|
| ~3,600/h | 25 / 42 / 25 min | 23 / 33 / 20 of 40 |
| ~4,150/h | 16 / 28 / 51 min | 14 / 20 / 33 of 40 |
| ~4,700/h | 46 / 52 / 53 min | 21 / 34 / 29 of 40 |

### Findings

1. ~~**The study demand (10,286 trips/h) was about 2.5× too high.**~~ *Withdrawn in Step 2:
   this only holds with SUMO's default drivers, whose jams are deadlocks.* Original text: The model is closest to the
   measured morning peak at about **4,000 trips/h**. The scenario results in
   [peace-ave-corridor.md](peace-ave-corridor.md) were run in a jam far worse than the real one,
   so their size (not necessarily their ranking) must be re-checked once calibrated.
2. **The model is unstable near real peak demand.** At the same demand, one seed gives 16 min
   and another 51 min. Real traffic slows smoothly from 8 to 16–22 min. The model tips into
   gridlock instead. A single demand number can't be fitted until this is fixed.
3. **The queue from the Square's SE corner (J16) spills back past J13.** Up to 34 of 40 R2 probes
   cannot enter just east of J13. The SE corner (15 incoming lanes) was also the worst place in
   the corridor study, so it is the first junction to calibrate locally.
4. **Without traffic the model is too fast, especially in the west half** (2.4 vs 4 min). Between
   J05 and J13 the model has only 2 signalised junctions. OSM is known to miss UB signals
   (see [data gaps](../data/README.md#known-gaps)), so missing signals on R1 are the first thing to check.
5. Fixed along the way: probes first routed through a 1-lane slip road at the SE corner
   (a routing shortcut, not real behaviour). They now keep to the main road's through lanes.

## Step 2: driver behaviour and gridlock (2026-12-11)

The script now takes driver settings and several seeds (`CAL_VTYPE`, `CAL_SUMO_ARGS`,
`CAL_SEEDS`, `CAL_TAG`). Settings × demand × seeds 1/2/3; R3 median, minutes (measured: 16).
Results: `results/calibration-driver-sweep.csv`.

| Setting | ~4,150/h | ~6,200/h | 10,286/h |
|---|---|---|---|
| c0 SUMO default (gap 2.5 m, reaction 1.0 s) | 16 / 28 / 51 | 55 / 52 / 55 (gridlock) | – |
| g1 gap 1.5 m only | 15 / 39 / 44 | 49 / 45 / 50 (gridlock) | – |
| t1 reaction 0.8 s only | 5.3 / 5.5 / 5.3 | 5.1 / 5.2 / 5.4 | – |
| c1 gap 1.5 m + reaction 0.8 s | 5.4 / 5.5 / 5.4 | 5.1 / 5.1 / 5.2 | 4.9 / 5.0 / 5.0 |
| **m2 gap 2.0 m + reaction 0.9 s** | 5.6 / 5.6 / 5.9 | 6.0 / 5.5 / 5.6 | **7.9 / 11.1 / 9.6** |
| c4 default + `--ignore-junction-blocker 20` | 5.6 / 5.6 / 5.7 | 5.6 / 5.6 / 6.6 | – |

(c2/c3 added impatience, red-light running and assertive lane changes to c1; no difference from c1.)

m2 at the full study demand (10,286/h): R1 2.0–2.5 min (measured 8), **R2 9–12 min (measured 9)**,
R3 8–11 min (measured 16). 10,275 of 10,286 cars finish (median wait 62 s); with default
drivers, only 2,961 of 6,779 finish at 7,200/h.

### Findings

*(Note 2026-12-23: findings 6, 7 and 9 rest on the m2 setting, whose moving traffic was largely cars colliding,
see Step 3, point 4. Treat them as withdrawn until the demand is fitted again.)*

6. **With default drivers the model's jams are deadlocks.** The behaviour flips on one setting:
   reaction time (`tau`) 1.0 s gives gridlock from ~3,000 trips/h, 0.9 s or less gives
   moving traffic up to the full study demand. Unblocking junctions after 20 s
   (`--ignore-junction-blocker`) has the same effect. Gap alone (g1) changes nothing.
   UB jams move slowly, so the deadlock regime is a model artifact, not UB behaviour.
7. **So Step 1's "demand 2.5× too high" is withdrawn.** It was fitted in the deadlock regime.
   With m2 the east half (R2) matches the morning peak at the full study demand.
8. **The west half (R1) never congests:** 2–2.5 min at every setting and demand, against
   8 min measured, and even below the measured 4 min at 03:00. No global setting can fix this,
   so it is a local problem. Two candidates: missing signals (finding 4), and the network box:
   its west edge (106.8935) is only ~300 m west of J05, so eastbound Peace Ave traffic coming
   from further west is under-represented in the random demand.
9. Seed spread with m2 at 10,286/h is still ~35 % (R3 7.9–11.1 min), above the 15 % target, but
   these are moving queues, not deadlocks.
10. Script note: the `probes_teleported` column only counts probes removed by a teleport
    (`vaporized="teleport"`), not every teleport.

Working setting for the next steps: **m2 (minGap 2.0 m, tau 0.9 s)**, tagged provisional. **2026-12-18: m2 runs with a 1 s step were collision artefacts; see Step 3.** It will be
re-checked once R1 is fixed and the demand level is fitted again.

## Step 3: error checking, model v2 (2026-12-18)

Model v2: `scripts/build_corridor_v2.py` → `output/corridor-v2/` (J16 lanes from
`scripts/make_j16_lanes.py` → `j16-lanes.con.xml`). Raw runs: `results/calibration-v2-check.csv`,
`results/calibration-v1-step05.csv`, `results/calibration-v2-step05.csv`.

Fixes:
1. **Missing signals J05–J13.** OSM has lights with pedestrian crossings on Peace Ave at
   ~106.9024 E and ~106.9064 E (Tserendorj St). v1 dropped both: `--tls.discard-simple` removes
   lights that are not at a full junction. v2 puts them back on both carriageways (30 → 32
   signal programs). Two more crossing lights right beside J13 (`8420678186`, `8420520244`)
   were tried and left out: as separate 90 s programs 50 m from J13 they gridlocked the
   square. They are probably run together with J13; revisit with J13's real plan.
2. **Box extended west:** west edge 106.8935 → 106.8800 E, now ~1.3 km west of J05 (was ~300 m).
   Demand kept at 10,286 trips/h with the same generator, so the trips are spread over a
   larger area.
3. **J16 lanes from OSM `turn:lanes`.** The model guessed differently on all 4 approaches:
   University St SB and Olympic St NB have 2 left-turn lanes in OSM (model: 1) and no right
   turn (slip roads); Peace Ave WB has no left onto Olympic St (model: yes); Peace Ave EB lane 0
   is right only, and there is no left onto University St (model: both wrong).
   Not applied: OSM marks Peace Ave EB lane 1 before J16 as a **bus lane** (`bus:lanes`),
   which would cut car capacity there by a lane. Check on site first.

Finding that changes Step 2:
4. **The "m2" driver setting causes collisions.** `tau=0.9 s` is shorter than SUMO's 1 s step,
   so cars collide and are teleported ahead. In a v2 run: 17,541 collision teleports +
   3,275 junction collisions vs only 509 "waited too long". Most R1 probes in Step 2 were
   collision teleports, so the R1/R3 times there were too short and **m2's "moving queues"
   were largely this artefact.**
5. With `--step-length 0.5` (no collisions), full demand (10,286 trips/h) gridlocks both models:
   v1 R1 47–55 min, v2 R1 and R3 stuck for every probe in all 3 seeds (measured 8 and 16 min).

Next: refit demand with `CAL_SUMO_ARGS="--step-length 0.5"` on v2 (sweep 0.2–0.8), and from
now on always use a step length ≤ tau. Then re-check the 03:00 time (target 4 min).

## Next steps

1. ~~**Gridlock behaviour (global):**~~ Done in Step 2 (m2, provisional). Original text: "box blocked" (`keepClear=false` everywhere) plus a 300 s
   teleport makes jams lock up. Test driver-impatience and junction-model settings
   (`impatience`, `jmIgnoreKeepClearTime`, `jmDriveAfterRedTime`) so jams in the model
   behave like UB's: slow but moving. Pass criterion: the 3 seeds agree within ~15 %.
2. **J16 SE corner (local):** compare the model's phases and lane-to-turn mapping with reality
   (OSM `turn:lanes`, photos or a site visit). Record what changes in a J16 hotspot file.
3. **R1 signals (local):** list the real traffic lights between J05 and J13, add the missing
   ones, then recheck the 03:00 time (target 4 min).
4. Re-query westbound times, and collect 2–3 more weekdays to see how much the "typical" values vary.
5. **Next, after Step 2:** fix R1 first (signals between J05 and J13, plus through traffic entering
   from the west of the box), then refit the demand level with m2, then J16.
