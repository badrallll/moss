# The four corners of Sukhbaatar Square in 3D, with solid cars

**Open in your browser:** [J13](https://badrallll.github.io/moss/sim/view.html?s=j13) · [J16](https://badrallll.github.io/moss/sim/view.html?s=j16) · [J17](https://badrallll.github.io/moss/sim/view.html?s=j17) · [J18](https://badrallll.github.io/moss/sim/view.html?s=j18). Or download a page and double-click it: no internet and no install needed. Mongolian and English.

| Page | Junction | Where in this README |
|---|---|---|
| [`index.html`](index.html) | J13, south-west: Central Post Office | most of it |
| [`j16.html`](j16.html) | J16, south-east: Peace Avenue × University Street | [The other three corners](#the-other-three-corners) |
| [`j17.html`](j17.html) | J17, north-east: Sambuu Street × University Street | same |
| [`j18.html`](j18.html) | J18, north-west: Sambuu Street × Sukhbaatar Street | same |

![The bus stop view: today's queue of buses reaches back into the junction](img/stop.jpg)

These are real junctions at true scale. J13, the south-west corner of Sukhbaatar Square, came first. Every car and bus has
its real size and weight. Tyres have limited grip. Nobody can pass through anybody: cars block each other, squeeze
past, touch and crash like solid things. We tested 25 fixes at J13, 17 to 22 at each other
corner, and every mix of the main cheap ones.

> **Read this first (2026-12-25).** The street and the vehicles are measured. Much of the traffic is assumed
> ([list](#what-is-real-and-what-is-a-guess-j13)). So the model can say which fix is better than another. It cannot
> promise minutes on the street.

## Answer for the Central Post Office (J13)

**No single cheap fix is enough. Five cheap ones together save about a quarter of the lost time on an ordinary day, and
about two thirds after a crash. The biggest step is closing the left turn from the east.**

| Minutes lost per person in a busy half hour | Everybody | Change | In buses | In cars |
|---|---:|---:|---:|---:|
| Today | 3.3 | | 3.4 | 3.8 |
| Best single cheap fix: board buses through all doors | 3.0 | −9 % | 2.9 | 3.7 |
| **Best cheap package (five fixes)** | **2.6** | **−23 %** | 2.5 | 3.0 |
| The same + a longer bus lane + 15 % of car people in buses | 2.0 | −41 % | 1.7 | 2.6 |
| **No left turn from the east + 2 cheap fixes** | **1.3** | **−60 %** | 1.5 | 1.2 |
| Everything together | 1.2 | −64 % | 1.3 | 1.1 |

**What to do first** (from a test of all 128 mixes of the seven cheap fixes):

1. Board buses through all doors.
2. Move the eastbound stop 50 m further away.
3. Let north and south go together. (2 and 3 are about equally good.)
4. Match the next signal to the east.
5. Keep the middle clear. On an ordinary day it adds nothing to the other four, and alone it costs about 10 %.
   After a crash it is the best cheap fix (next table).

- **The price of closing the left turn:** 900 cars an hour must use other streets. It still pays if going round costs
  each of them less than about 24 minutes (16 if the cheap package is already there).
- **These make it worse:** right turn on red (+84 %), a green only for people walking (+88 %), a 240 s cycle (+48 %).
- **These change little:** a footbridge (0 %), a third lane to the south (−8 %), a bus stop after the junction for
  westbound buses (+1 %). Differences under about 3 % mean nothing.

![Today on top. Below: no left turn from the east + 2 cheap fixes. Both after the same 14 minutes](img/compare.jpg)

*Today on top. Below: no left turn from the east + 2 cheap fixes. Both after the same 14 minutes.*

This is the average of 12 runs per fix. All 25 fixes are in the page and in [`results/fixes.csv`](results/fixes.csv).

### Bad days

| Minutes lost per person | Snow | Ice | A crash stands in the middle, 15 min | East exit shut, 10 min |
|---|---:|---:|---:|---:|
| Today | 5.6 | 10.9 | 23.4 | 10.9 |
| Keep the middle clear, alone | 5.7 | 9.3 | **8.8** | **6.1** |
| The next best cheap fix alone: a longer bus lane | | | 17.0 | 9.0 |
| Best cheap package | 4.6 | 8.3 | 8.0 | 5.3 |
| No left turn from the east + 2 cheap fixes | 1.6 | 3.4 | 8.5 | 5.0 |
| Everything together | 1.4 | 2.4 | 10.3 | 3.6 |

- **Take crashed cars away fast.** If they leave after 3 minutes, not 15, the loss today falls from 23.4 to 6.9 minutes.
  With the cheap package it falls to 3.6.
- Average of 6 runs. On ice and after a crash single runs differ a lot (ice today: 8 to 15 minutes), so only big
  differences count there.
- **Corrected on 2026-12-25.** The first version said 21 minutes for ice today. That was too high: in some runs cars stayed
  stuck for ever, because of [mistakes in the model](#stuck-cars-mistakes-we-found-and-fixed).

## The other three corners

> **The traffic here is our estimate.** Nobody has published a count for J16, J17 or J18. We chose the flows so that the
> queues are as long as in the satellite pictures. The streets, vehicles and physics are as real as at J13. Use the
> order of the fixes, not the exact minutes.

**At all three corners closing left turns helps much more than the cheap fixes alone.**

| Minutes lost per person in a busy half hour | J16 south-east | J17 north-east | J18 north-west |
|---|---:|---:|---:|
| Today | 3.3 | 2.2 | 1.4 |
| Best cheap package | 1.8 (−46 %) | 1.7 (−24 %) | 0.9 (−33 %) |
| **Some left turns closed + cheap fixes** | **1.1 (−67 %)** | **0.9 (−60 %)** | **0.6 (−58 %)** |
| Everything together | 1.0 (−70 %) | 0.4 (−81 %) | 0.4 (−74 %) |
| Best cheap package if our guesses are wrong | −12 to −79 % | −15 to −45 % | −11 to −67 % |
| Left turns closed + cheap, if our guesses are wrong | −52 to −88 % | −55 to −74 % | −46 to −80 % |

| | Cheap package, best first | Left turns closed | Cars that must go another way | It still pays if going round costs each less than |
|---|---|---|---:|---:|
| J16 | Board through all doors; match the Post Office signal; bus lane up to the signal; keep the middle clear | From the north and the south (the only ones there) | 560 an hour | 42 min |
| J17 | No parking on the east and north roads; smart signal; 187 s cycle; keep the middle clear | From University Street | 245 an hour | 28 min |
| J18 | More green at the next signal (J17); smart signal; keep the middle clear | From Sambuu Street | 260 an hour | 22 min |

The left-turn package at J17 has the same cheap fixes without the 187 s cycle.

- **These make it worse:** a shorter cycle at J17 (+33 %; at J16 the runs differ too much to say), more green for the longest queue at J16 and J17
  (+25 %, +32 %), a green only for people walking at J17 and J18 (+44 %, +51 %), a longer cycle at J18 (+35 %).
- **J17 and J18 are not tested together.** They are 215 m apart. The J18 package needs more green for Sambuu Street
  at J17, and the J17 package needs a longer cycle there. Plan the two signals as a pair.

| Bad days, minutes lost per person | Snow | Ice | A crash stands in the middle, 15 min | The full exit shut, 10 min |
|---|---:|---:|---:|---:|
| J16 today / cheap / left turns closed + cheap | 3.9 / 2.7 / 1.2 | 9.6 / 8.3 / 2.7 | 19.7 / 6.0 / 4.2 | 10.2 / 4.6 / 3.7 |
| J17 | 4.7 / 2.8 / 1.1 | 9.6 / 6.1 / 1.8 | 13.6 / 8.8 / 4.7 | 6.2 / 3.3 / 1.6 |
| J18 | 3.3 / 1.7 / 1.1 | 6.2 / 4.2 / 3.4 | 9.9 / 6.1 / 2.7 | 3.2 / 2.5 / 2.0 |

- **Keep the middle clear** saves 37 to 46 % after a crash, alone. On an ordinary day it does almost nothing at J17 and J18.
- **Take crashed cars away fast:** after 3 minutes, not 15, the loss today falls by about two thirds at each corner.

![South-east corner. Today on top. Below: no left turns + 4 cheap fixes](img/j16.jpg)

*South-east corner after the same 10 minutes. Today on top. Below: no left turns + the 4 cheap fixes.*

Pictures of the [north-east](img/j17.jpg) and [north-west](img/j18.jpg) corners. All numbers: `results/j16`, `results/j17`, `results/j18`.

## Why it jams at J13, in the model

1. After the junction, eastbound buses stop 57–98 m further on. Each stands there about 30 seconds.
2. When several arrive together, their queue reaches back into the middle of the junction.
3. Cars turning left from the east then cannot get out. They stand in the middle and block the south and the north.
4. So each direction loses part of its green, and more cars arrive (about 5,550 an hour) than get through (about 5,060).

In the page, press **Why do they stand?** to see this in colours.

## What is real and what is a guess (J13)

| Real | From |
|---|---|
| Road edges, lanes, stop lines, crossings | Satellite picture of 7 April 2026 (0.3 m per pixel), checked on five other dates |
| Length, width, weight, turning circle | Makers' numbers |
| Grip, braking, crashes | Physics: friction, momentum, true shapes |
| Total traffic: 5,549 car units an hour (a bus counts as 2) | [JICA 2022](https://openjicareport.jica.go.jp/pdf/12367587.pdf), page 3-48 |
| People get 40 seconds of green | [Traffic Control Centre, 4 September 2024](https://newmm.mn/n/12317) |
| No left turn from the west, since 15 August 2017 | [itoim](https://itoim.mn/article/%D0%BC%D0%B0%D1%80%D0%B3%D0%B0%D0%B0%D1%88%D0%B0%D0%B0%D1%81-%D0%B4%D0%B0%D1%80%D0%B0%D0%B0%D1%85-%D0%B4%D0%BE%D0%BB%D0%BE%D0%BE%D0%BD-%D1%83%D1%83%D0%BB%D0%B7%D0%B0%D0%B2%D0%B0%D1%80%D0%B0%D0%B0%D1%80-%D0%B7%D2%AF%D2%AF%D0%BD/10058) |
| People in a car 1.83, in a bus 39.5 | [JICA 2013](https://openjicareport.jica.go.jp/pdf/12119830_01.pdf) |
| Buildings and trees | OpenStreetMap; most heights are estimates |

| Guess | Value used | If it is wrong |
|---|---|---|
| Green times for cars, 180 s cycle | 45, 45, 35, 35 s | not tested; a 130 s or a 240 s cycle is worse |
| How many cars turn which way | 900 of 5,550 turn left from the east | tested ±30 % |
| Buses | 100 an hour each way on Peace Avenue | tested 60 and 140 |
| Time at the bus stop | 30 s | tested 20 and 45 s |
| People on foot | 600 an hour on each crossing | tested 300 and 1,200 |
| Drivers who keep the middle clear today | 30 % | tested 0 % and 60 % |
| The next signal to the east | 75 s of green in 180 s | tested 60 and 90 s |
| Grip on snow and ice | 0.3 and 0.15 (dry 0.8) | see bad days |

We changed these guesses in 15 ways and ran the fixes again. Time lost, against today:

| | Worst case | Best case |
|---|---:|---:|
| Best cheap package | −17 % | −36 % |
| No left turn from the east + 2 cheap fixes | −51 % | −69 % |
| 15 % of car people take the bus | −2 % | −41 % |
| Third lane to the south | +9 % | −25 % |

So the first two clearly help in every case. The other two do not always.

## Does it behave like real traffic?

`node tests/check.mjs` compares the engine with physics, makers' numbers and street counts. It takes about a minute.

| Test | Model | Should be |
|---|---|---|
| Braking from 50 km/h: dry, snow, ice | 12.7, 33.8, 67.7 m | 12.3, 32.8, 65.5 m (physics), up to 12 % more |
| Turning circle of six vehicles | 9.6 to 21.5 m | the maker's number, within 3 % |
| Momentum lost in a crash | 0.0000 % | nothing |
| Bus hits a small car | bus −4, car +48 km/h | in the ratio of their weights |
| Deepest overlap of two vehicles, with snow and a crash | 0.0 cm | under 5 cm |
| Alone on each of the 37 ways through, dry and ice | at most 0.39 m off the lane centre | under 0.6 m |
| Cars per lane in an hour of green | 1,945 | 2,000 (JICA 2022) |
| The same on snow | −21 % | −20 % ([Utah, 2001](https://nacto.org/wp-content/uploads/modifying_signal_timing_during_inclement_weather_perrin.pdf)) |
| Traffic through the junction | 5,060 car units an hour | 5,549 (JICA 2022), within 10 % |
| Average queue: west, east, north, south | 180, 153, 149, 111 m | satellite pictures: over 160, up to 200, over 120, 95 to 155 m |

These are the main ones. All 26 checks pass. `node tests/corners.mjs` checks the other three corners: 35 of 35 pass.

Not tested: how often real drivers crash here. **Do not use this model to count crashes.**

### Stuck cars: mistakes we found and fixed

A real jam opens in the end. In early versions some model jams on ice, after a crash or behind a shut exit never did.
The causes were mistakes in the model, for example people boxed in between bumpers, or an order to reverse that another
rule refused. We fixed them and ran everything again: 3,474 runs, and no jam lasts for ever.

As a last resort, when nothing moves for minutes, people push one car aside. The model counts it: it happened in 114 of
780 bad-day runs, and in 5 of the 2,694 others.

## Where it disagrees with our older studies

Our [older model](../sw-se-package.md) said that keeping the middle clear is the best single fix. Here that is true only
on bad days. A likely reason: the older model let only about 500 vehicles an hour through this corner, and JICA counted
about ten times more. So in that model every day was a bad day. Here 5,060 car units get through, and drivers can steer
round each other, as they do on the street. Neither model is proof: that needs a count on the street.

## The page

- Pick a fix. The same jam then runs twice: today, and with the fix. **+** combines fixes.
- **Why do they stand?** colours every car by the reason it waits. Click a car to read its reason.
- **Make a crash**, **Snow**, **Ice**, **Contact boxes**. Click a car, then **Drive it yourself** (arrow keys, or the buttons on a phone).
- Addresses can hold a view: `index.html#fix=noES&cam=stop&lang=en`.

## Run it again

Needs only [Node](https://nodejs.org), no packages.

```
node tests/check.mjs            # is the engine right?
node run_all.mjs fixes          # 25 fixes and today, 12 runs each
node run_all.mjs mix            # all 128 mixes of the seven cheap fixes
node run_all.mjs mixturn        # the same with the left turn from the east closed
node run_all.mjs bad            # snow, ice, a crash, a shut exit
node run_all.mjs guess          # the same fixes when our guesses are wrong
node build.mjs                  # puts everything into index.html

node tests/corners.mjs          # the other three corners: is the engine right there too?
node run_all.mjs j16 fixes      # another corner: put j16, j17 or j18 first, in any line above
node build.mjs j16              # makes j16.html
```

All four junctions take about three and a half hours on a six-core computer. Each run fills the streets for 500 seconds, then measures
30 minutes (17 for the mixes, which run 4 times each at J16, J17 and J18). All fixes get the same cars arriving at the same moments.

| File | What it is |
|---|---|
| `src/map.js` | Lanes, turns, crossings and kerbs, in metres |
| `src/sim.js` | The engine: drivers, tyres, contact, signals, people on foot |
| `src/fixes.js` | Every fix, bad day and guess, as settings |
| `src/city.js`, `src/cars.js`, `src/page.js` | The 3D picture |
| `src/j16.js`, `src/fixes_j16.js`, `src/scene_j16.js`, `src/text_j16.js` | The south-east corner: streets and traffic, fixes, 3D place, texts. The same for `j17` and `j18` |
| `src/kit.js`, `src/fixkit.js`, `src/corner.js` | Tools that the three corners share |
| `results/*.csv`, `results/j16/…` | Every single run |

## What the numbers do not include

- Cars sent to other streets lose time there and slow others down. The model does not see it.
- People who change to the bus may walk and wait longer. That is not counted either.
- Each junction is alone, with about 250 m around it. The four corners are not joined in one model. A jam that comes from further away is not in the model.
- "Smart signal" is our own simple rule, not a product.
- The tunnel is a best case. The next junction is only 200 m away, so the ramps may not fit.

## Credits

Buildings and trees © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright). 3D library:
[three.js](https://threejs.org) (MIT, `lib/LICENSE.three`).
