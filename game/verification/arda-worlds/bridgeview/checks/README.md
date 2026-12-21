# Bridgeview · release checks

[Comparison results](regression.json) cover Chartfold and Bridgeview. At 320 × 568, Breakwater’s raised bridge grew from 1,057 to 7,269 visible WebGL pixels at 1×. Rosevault’s grew from 1,674 to 10,948. The player kept the same footing, heading and zoom.

| Crossing | Chartfold | Bridgeview |
| --- | --- | --- |
| Breakwater | [Before](before-breakwater-raised.jpg) | [After](after-breakwater-raised.jpg) |
| Breakwater return | [Before](before-breakwater-return.jpg) | [After](after-breakwater-return.jpg) |
| Rosevault | [Before](before-rosevault-raised.jpg) | [After](after-rosevault-raised.jpg) |
| Rosevault return | [Before](before-rosevault-return.jpg) | [After](after-rosevault-return.jpg) |

## What the camera sees

Use **1×** to look beside the bridge and **Cover view** to examine a shelter. At 2× the central deck fills more of the picture. On Rosevault’s return, increasing the 288 px wide frame from 70 to 203 px tall increased deck pixels from 3,777 to 24,453 but left only four side cover pixels in WebGL and none in Canvas. At 1× the new WebGL view retains 4,403 cover pixels. In a browser-only trial, frame heights of 120, 135, 150, 160 and 170 px at 2× retained 221, 124, 56, 34 and 11 cover pixels. No height override ships with the game.

We replayed the compact touch survey’s poses and canvas sizes for all 24 worlds in WebGL. All 48 approaches gained bridge pixels at both zoom levels. The minimum was 7,269 at 1× and 10,172 at 2×. Side cover contributed pixels on 30 → 29 approaches at 1× and 27 → 24 at 2×. Cloudbell Conservatory’s raised view lost a 26-pixel sliver at 1×. At 2×, Salt Archive’s raised view, both Opal Viaduct views and the Cloudbell return also lost side cover.

The test repeats a frame with the bridge or fitted cover instances removed and counts changed pixels. A restored frame must match exactly. We repeated one unstable Tideglass frame. The survey counts the whole canvas. The two detailed world checks also exclude the Expand control and test Canvas. Cover here means the fitted objects at server cover positions. The test does not identify every background landmark or measure combat visibility. In `crossings.survey`, each row gives height, bridge pixels and cover pixels, ordered by raised 1×, raised 2×, return 1× and return 2×.

## Movement and combat

- The client walked, ran and crouched across both sides of every bridge in 144 trials at 60 Hz. All 20,530 steps matched the collision and visual floors, climbed onto the deck and returned to ground.
- Both builds matched 384 spawn slots, 150 cover positions, 3,072 opening results, 2,368 fixed bot visits, 384 pursuits and six existing pursuit contacts. All 31 live rooms per release passed. We paired navigation records by world because completion order varied.
- All 2,211,840 sight samples matched, including 596,772 clear. Breakwater preserved 120 routes, 128 opening races, 72 actor masks and the outcomes of 120,336 room shots, 7,808 moving shots and 122 additional shots. All 64 controlled room windows and 53,260 player records matched.
- All 480 static frames, 48 light directions, 139,152 floor samples and 196,788 frames across 286 directed paths passed. The 22 guided walks kept 76 stops and 98 saved states.
- Ten atlas trips per build preserved clues, dismissals, postcards, late responses, 503 recovery and the changed map fallback. Background sound and footsteps began silent. All four saved combinations, mute, hidden tabs and silent exit passed.

The only changed web asset was yard.css and its compressed copies. Server build labels changed from e2fc257fe to eed8fe6a1. All 3,994 method bodies and managed resources matched. Four alternating pairs of fresh native processes replayed the visits. Median wall time was 1,838.98 → 1,848.15 ms and CPU time was 1,929.69 → 1,937.50 ms. Breakwater took 113.96 → 114.81 ms. These local simulation timings exclude network latency and client rendering.

## Repeat

Run the [driver](../../../../qa/bridgeview_checks.py) with .NET 10 SDK, Node 22+, Python, Playwright, Pillow and Chrome. Serve both builds independently. Touch tests use Chrome emulation.

```powershell
python -B game/qa/bridgeview_checks.py .local-check/chartfold-r2 .local-check/bridgeview-live .local-check/bridgeview-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7306
```

The browser stage can collect its own touch dimensions. The last stage saves the report and eight photographs under `verified` in the scratch directory.
