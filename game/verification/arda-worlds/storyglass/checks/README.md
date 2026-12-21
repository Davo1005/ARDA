# Storyglass · release checks

[Results](regression.json) compare Gatefold and Storyglass across 24 sectors. In Salt Archive and Reedline Conservatory, holding forward from Explore now takes the player through the outer door at walking, sprinting and crouching speeds. Previously both cameras faced a wall. All 24 starting positions and the other 22 headings stayed fixed.

## Door visibility

Each new centre ray passed through the middle of the doorway with no solid at eye height. The previous headings missed by 90° in Salt Archive and 68.20° in Reedline Conservatory. From the same position, the old forward controls reached a wall in every trial.

The table counts visible pixels in the opening at three screen sizes. Both renderers measured zero at each size in Gatefold.

| Door | Renderer | 320 × 568 | 568 × 320 | 1120 × 790 |
| --- | --- | ---: | ---: | ---: |
| Salt Archive | WebGL | 2,551 | 2,806 | 22,156 |
| Salt Archive | Canvas | 2,494 | 2,806 | 22,360 |
| Reedline Conservatory | WebGL | 2,541 | 4,041 | 31,589 |
| Reedline Conservatory | Canvas | 2,451 | 3,983 | 32,042 |

We derived each opening from the two wall blocks on either side. A temporary rectangle spanned the gap, 2.4 m high and centred 5 cm beyond the exterior wall. We changed its colour and counted pixels that changed inside the displayed canvas, excluding the Expand button. Each unmodified frame had to return exactly. This measures the visible part of the gap to walking height. It does not measure how easy it is to recognise a sign. The test adds the rectangle only inside the browser.

| Forward input at 60 Hz | Salt Archive | Reedline Conservatory |
| --- | ---: | ---: |
| Walk | 128 ticks | 115 ticks |
| Sprint | 92 ticks | 82 ticks |
| Crouch | 255 ticks | 230 ticks |

These counts end once the camera centre has passed the outside wall by the full 450 mm radius. We used the released camera and checked that keyboard and simulated forward touch reached identical coordinates at each tick. Across all 24 entrances we also replayed the first 200 ms in four directions at all three speeds. Each renderer passed 288 trials per build with no measured overlap and a minimum starting margin of 200 mm. The 568 × 320 controls, hints and 24 crew signs all fit. Chrome emulated touch and rotation.

## Story controls and postcards

At 320 × 568 the Water tug view grew from 288 × 173 to 288 × 211 at both zoom levels. The corresponding PNG grew from 288 × 232 to 288 × 270. Each exported file matched its own original after a reload. The checks retain separate image digests, dimensions and control bounds for each release. Both modes passed movement, cancellation, returning to Explore, profile separation, focus and removal.

Ten atlas trips per build checked open and dismissed clues, delayed responses, an unavailable destination and a changed map revision. The last case dropped the earlier clue and kept the original entrance position, heading and choices. The atlas controls leave a 288 × 149 viewport on this return in both builds. Background sound and steps began silent. All four saved combinations, mute, hidden-tab cutoff and silent exit passed.

## Play and rendering

- Both teams retained 384 starts, 150 cover positions and 3,072 opening outcomes. Both builds passed 31 live rooms, 2,368 fixed bot visits and 384 pursuits with six existing contacts. We paired navigation results by world to handle parallel completion.
- All 2,211,840 sight samples matched, including 596,772 clear. On every bridge, three speeds in both directions gave 144 traversals and 20,530 matching floor samples.
- Breakwater kept 120 routes, 128 opening races, 72 actor masks, 120,336 room shots, 7,808 moving shots and 122 focused shots. All 64 controlled clock windows matched. Across 48 room checks, 53,260 player records matched on all 37 fields. Independent live samples may vary.
- All 480 static frames, 48 light directions, 139,152 floor samples and 196,788 frames on 286 directed paths passed. The 22 guided walks kept 76 stops, 9,002 matching camera frames and 98 saved states.

Only `yard.css`, `client.js`, `assets/lobby-look/landmark-poses.js` and their compressed copies changed in the web package. Server build labels advanced from 465e5c0fb to 561450ef0. All 3,994 method bodies and managed resources matched. We repeated browser checks on the final package, reusing native runs after verifying identical server bytes across all three Storyglass builds.

Four alternating pairs of fresh native processes replayed all fixed visits. Median wall time went from 1,844.17 to 1,847.93 ms and CPU time from 1,929.69 to 1,882.81 ms. Breakwater took 116.93 and 113.80 ms respectively. These local simulation timings exclude network and client rendering costs.

## Repeat

Serve both releases independently. Run the [driver](../../../../qa/storyglass_checks.py) with .NET 10 SDK, Node 22+, Python, Playwright, Pillow and Chrome.

```powershell
python -B game/qa/storyglass_checks.py .local-check/gatefold-r2 .local-check/storyglass-r3 .local-check/storyglass-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7313
```

The driver writes `verified/regression.json` beneath the scratch folder. Look under `entrances.worlds` for camera poses, path digests, rays and mask counts. Each view records its viewport size and actual drawing dimensions.
