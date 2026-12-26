# Sukhbaatar Square in 3D

Replay of our SUMO runs in 3D: `index.html` (open in a browser; needs internet for three.js and the
recorded `data/`). Red = under 5 km/h, white/blue = moving. Teal = footbridges, dark red = bus lane.

**[Open it in your browser](https://badrallll.github.io/moss/sim/view.html?s=square)** (about 5 MB).

| Button | Study scenario (60 % demand, 600 people/h, seed 1) |
|---|---|
| Өнөөдөр | K0 today (`sw-se-package.md`) |
| Багц засвар | B1 junction package (`system-package.md`) |
| Багц засвар + 30 % цөөн машин | B3 |
| Багц + автобусны эгнээ + зохицуулагч | C7 officer rule at J13/J16 (`lanes-islands.md`) |

## Rebuild
```
docker run --rm -v "$PWD":/w -w /w ghcr.io/eclipse-sumo/sumo:latest sh -c \
  'for k in map K0 B1 B3 C7; do python3 scripts/export_square_3d.py $k; done'      # about 2 min
cd 03-solution-simulation/square-3d
PAGE=index.html FFMPEG=/path/to/ffmpeg node ../no-signal-junction/render-video.js ../output/video/square-3d.mp4
```
`data/` is git-ignored here. The published copy (about 19 MB) is in [`docs/sim/square/data/`](../../../../docs/sim/square/data/).

## Data format

Use these files in your own viewer; you do not need SUMO. Each `data/<name>.js` sets `window.SQ[<name>]` to one JSON object.
Distances are metres from the middle of the map, x to the east and y to the north.

**A run** (`K0.js`, `B1.js`, `B3.js`, `C7.js`), one record per second from `t0` (second 600 of the simulation):

| Field | Meaning |
|---|---|
| `net` | which street layout in `map.js` this run uses |
| `n`, `np` | number of vehicles and of people on foot in each second |
| `cars` | base64 of little-endian int16, 5 numbers per vehicle: id, x × 20, y × 20, angle × 50 (degrees, 0 = north, clockwise), speed × 100 (m/s). x and y are the middle of the front bumper |
| `peds` | the same, 3 numbers per person: id, x × 20, y × 20 |
| `types` | by vehicle id: 1 = bus, 0 = car |
| `tls` | by signal: second, state, second, state… Only changes are stored. States are SUMO letters (G/g green, y yellow, r red) |
| `arrived`, `passed` | running totals: trips finished in the whole model, and vehicles that left J13 or J16 |

To read second `i`, skip the first `n[0] + … + n[i-1]` vehicles in `cars`.

**The map** (`map.js`):

| Field | Meaning |
|---|---|
| `half` | half the width and half the height of the map |
| `nets.<net>.lanes` | `[width, 1 if another lane is on its left, 1 if bus only, [x, y, x, y…]]` |
| `nets.<net>.walks`, `cross` | pavements and zebra crossings: `[width, [x, y…]]` |
| `nets.<net>.nodes` | junction areas: `[x, y…]` |
| `nets.<net>.heads` | stop lines: `[signal id, positions in its state text, x, y, angle in radians, width]` |
| `bridges`, `buildings` | footbridges `[x, y…]`; buildings `[height, name, [x, y…]]` |
| `J`, `square` | positions of J13 and J16, and of the square |

Map data © OpenStreetMap contributors (ODbL). **Show the warning below wherever you show these runs.**

## Read this with care
- **Re-run before quoting (note added 2026-12-23):** *today* (K0) has the bus-stop error described in
  [chain-failure.md](../chain-failure.md#two-errors-found-in-the-earlier-v2-bus-models), so 49 % -> 81 % may be overstated.
- Minutes 10-25 of one run (seed 1). "Cars out" counts vehicles leaving a 30 m circle round J13 or
  J16; a car that uses both counts twice. The film's 49 % -> 81 % trips done is the studies' 3-seed mean.
- Demand and signal plans are not calibrated to real counts. Compare options, not a forecast.
- Vehicles are drawn 40 % larger and buildings at 40 % height, so the streets can be seen. Most
  building heights in OpenStreetMap are estimates. Plaza and statue are simple stand-ins.

## Sound
`make_audio.py` synthesises the soundtrack (original, no samples). Then:
```
uv run --with numpy make_audio.py /tmp/s.wav
ffmpeg -i ../output/video/square-3d.mp4 -i /tmp/s.wav -map 0:v -map 1:a -c:v copy \
  -af "highpass=f=38,bass=g=-7:f=140,treble=g=4:f=2500,volume=3.3dB,alimiter=limit=0.8:level=false" -c:a aac -b:a 192k ../output/video/square-3d-sound.mp4
```
