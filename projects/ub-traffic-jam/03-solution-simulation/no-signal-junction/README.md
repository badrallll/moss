# Junction without traffic lights (concept)

3D animation of a signal-free junction, in the style of the
[Interesting Engineering short](https://www.youtube.com/shorts/omaxJ8lKdl4). Nobody turns left or
crosses: side-road cars turn right, use a U-turn loop in the median, then turn right again.

**[Open it in your browser](https://badrallll.github.io/moss/sim/view.html?s=junction)**

- `index.html` : interactive 3D page (open in a browser; three.js loads from unpkg, so it needs internet)
- `sim.js` : traffic model (car following + lane changes). Separate from the SUMO models.
- `test-sim.js` : `node test-sim.js` checks for overlapping cars, jumps, stops and missed turns
- `render-video.js` : `FFMPEG=/path/to/ffmpeg node render-video.js ../output/video/no-signal-junction.mp4`

## Model result (30 simulated minutes, 3 seeds, made-up demand)
| Demand | Through the junction | Behaviour |
|---|---|---|
| x1 | about 3,400 veh/h | free flow, 39-40 km/h |
| x1.25 (in the video) | about 4,100 veh/h | free flow, 38-39 km/h |
| x1.5 | about 5,000 veh/h | starting to fail: some missed turns and stops |
| x2 | about 5,400 veh/h | jammed, 16-19 km/h |

Above x1.25 a few cars overlap in the model, so treat the x1.5 and x2 rows as rough.

## Limits
- **Not a real UB junction** and not calibrated. No pedestrians, bus stops, snow or ice.
- Size as drawn: main road about 49 m kerb to kerb, loops 240 m each side of the junction.
- Traffic never stops, so pedestrians need bridges or underpasses.
