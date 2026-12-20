# Cerulean Lift · Northreed return

The new north tie reproduces the focused and crossing measurements of the [8 mm trial](../../bluewire/lamp/trial/). Both renderers retain a visible rival at all 82 newly marked crossings from both directions. The room blocks every one of those shots in a duel and in the occupied room. A player can see parts of the rival through the frame while the centre line meets the lamp.

[Bluewire crops](before/crossings.png) · [Northreed crops](after/crossings.png) · [Measurements](comparison.json) · [Room checks](../routes/)

## How to read the images

The top row shows the game view without a HUD. The bottom row shows the target’s depth-tested silhouette including held gear, with boot shadows excluded. Brighter pixels mean greater coverage. Each 64 × 64 crop is enlarged 4× by nearest neighbour from an 800 × 450 WebGL frame. Both builds use the same upper-left origin, recorded in pixels in `comparison.json` under `sheet`. Left to right, each count is the number of pixels with nonzero target coverage.

| Aim and tick | WebGL 800 × 450 | Canvas 640 × 360 | Full WebGL frame |
|---|---:|---:|---|
| A6 → C6, 413 | 236 → 235 | 165 → 165 | [Before](before/a6-413.webp) · [After](after/a6-413.webp) |
| C6 → A6, 413 | 383 → 381 | 236 → 230 | |
| A8 → C6, 426 | 240 → 240 | 132 → 132 | |
| C6 → A8, 426 | 352 → 343 | 220 → 213 | [Before](before/c6-426.webp) · [After](after/c6-426.webp) |

These four views use C6 assigned to A, the opposing player to B, the Fitter model and slot 19. The observer looks from their native position toward the other player’s native horizontal position. The visible rival uses the game’s 20 Hz movement samples at 4,500 ms plus tick × 1,000/60 ms. A second pass puts the rival at the exact 60 Hz room coordinates with the same gait. Both mark assignments are in the measurements. A leading A or B in an `extra` key is C6’s mark.

## Results

* The new enamel tie is centred at (6.55, 1.21, −19.89) m. Six quads add 12 triangles, bringing the frame to 568 triangles within the original bounds. The 408 × 8 × 6 mm box doubles the height of the [earlier 4 mm tie](../../bluewire/routes/isolated-north.json). The [full-precision room paths](../../bluewire/routes/direct.json.gz) travel 6.630–6.904 mm inside it. The closest X or Y edge at either face is 4.000 mm away, or 3.999987 mm with float32 vertices. The earlier trial used rounded lamp entry and exit coordinates. Its crossings agree with the full paths to within 0.0001 mm.
* The 8 mm face projects to 0.216–1.397 px vertically at 800 × 450, using a 562.5 px focal length and the near depth from each seat. This is a geometric projection. Pixel counts cannot establish that a player will recognize the tie at that distance.
* The 82 contacts × two eyes × two presentations × four display settings give 1,312 duel readings. All retain a target and a colour difference when it is drawn. Of 950 changed masks, 414 cover fewer pixels. The greatest proportional reduction is 252 → 241 in Canvas for C6 looking at A6 at tick 422 with the 20 Hz presentation.
* Across 11,178 wider WebGL comparisons, 242 masks change and 60 shrink. All 5,259 previously visible samples remain visible. Of the 2,154 controls aligned to confirmed recipients, 16 shrink. The greatest proportional reduction for those is 22 → 21 at A3 looking at C8 on tick 36 with smoothing off at 360. In the occupied downhill test A3 still blocks the view from A6 toward C8 at ticks 36–39 for both assignments. Brake and aid chest controls match exactly.
* The 528 focused readings overlap the wider sample. Twenty-five masks change and eleven shrink. The largest relative change is A3 looking at C8 at tick 28 in a separate Canvas duel, 20 → 18. No target vanishes. At tick 28, occupied A3 retains the same mask and 69, 15, 46 and 43 pixels respectively across WebGL 800 × 450, WebGL 360 × 204 without and with smoothing, and Canvas 640 × 360. At 960 × 540 the fan, half-lit and lit signal images match byte for byte in each renderer. Only the northbound image changes in each set.

## Comparing both north ties

The [earlier 4 mm publication](four-mm.json) retains hashes and counts. It covered the same 82 additional lines. Measured against Bluewire, the thinner version reduced fewer masks. Neither gauge fully hid a previously visible target. The separate moving return test addresses how consistently a player can see the wire itself.

| North tie | Smaller broad masks | Smaller confirmed masks | Smaller focus masks | Smaller crossing masks |
|---|---:|---:|---:|---:|
| 4 mm | 36 | 8 | 7 | 206 |
| 8 mm | 60 | 16 | 11 | 414 |

## Repeat

Serve Bluewire on 5081 and Northreed on 7232, or pass equivalent addresses to each capture with `--url`. Use Python with Pillow, Playwright and Chrome. Run from the project root.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/northreed_lamp.py'
python -B $script before
python -B $script after
python -B $script seal
```

The browser loads the two published scenes directly. The test reads WebGL alpha against scene depth and Canvas target depth changes. Each `checks.json.gz` stores the served module hash, frame vertices, reference image hashes, focused readings and changed wide samples relative to [Fanlight](../../fanlight/edges/). The seal checks both full WebGL digests against records reconstructed from [Wickglass](../../wickglass/motion/), Fanlight and the measured changes. It also checks the focused and crossing results from the 8 mm trial, verifies coordinates against the Northreed room replay, and validates crop counts and lossless frames. The original 4 mm digest and summary are rechecked against the archived trial. Exact image hashes can depend on the browser and graphics device. Atlas thumbnails and frame timing are outside this test.
