# Drydock · Rain through open doors

Open the [Armenian viewer](../index.html) directly from disk. Switch renderer or use the slider to compare three matched moments. Play loops those three samples in slow motion. The 4× button uses the same focus on both sides. Select a point in either image to move the focus. The optional yellow overlay shows the pixels affected by rain with a dark one-pixel outline for contrast. The links in the captions always open the original unmarked frames.

## Cameras

The [Breakwater A2 replay](../../breakwater/views/comparison.json) puts the camera at (17.58, 3.2, 16.78) facing the kitchen from 22 cm outside the eave. The old camera-only shelter check let rain cover the dry room. At step 306, the Icebound frame matched Breakwater’s A2 rail photograph pixel for pixel in both renderers. The camera, actor feet, yaw, equipment and gait are fixed by Breakwater’s [native movement](../../breakwater/traces/after.json.gz). The other seven cameras show the world without actors. Their clocks use the same 16,508, 16,618 and 16,824 ms instants. The viewer samples each instant separately and adds no intermediate poses.

| Through the camera at 16,618 ms | Icebound WebGL / Canvas | Drydock WebGL / Canvas |
|---|---:|---:|
| A2 from the threshold | 590 / 590 | 0 / 0 |
| Stair and stove | 0 / 0 | 0 / 0 |
| Yard through the open door | 0 / 0 | 234 / 233 |
| Upper window above the book | 0 / 0 | 79 / 79 |
| Open yard | 604 / 604 | 604 / 604 |
| Ice house | 0 / 0 | 258 / 258 |
| Western repair loft | 0 / 0 | 52 / 52 |
| Market | 0 / 0 | 105 / 105 |

## Measurement

The [comparison](comparison.json) includes the camera poses and all 48 pairs. Each 640 × 360 photograph comes from the standard arena renderer at 1×, full environment detail and normal motion, with no first-person equipment or HUD. The same instant is rendered again, omitting only the pale-blue canvas rain stroke. Each count is the number of distinct pixels with a changed RGB channel. The mask index is `640 × y + x`, starting at the upper left. It includes faint antialiasing. Different backgrounds can change rounding by one pixel. The second render is a private measurement and never replaces the displayed scene.

All paired frames match exactly with the stroke omitted. Outdoor controls and the stair room match even with weather on. Repeated photographs share the same path, leaving 60 unique lossless WebPs for 96 frame requests. The six protected screen regions in `guards` cover portions of the door and market jambs, the window desk, the ice house sill and the west repair loft’s lintel and post. No rain pixels remain in these regions. A separate sample records rain on the outdoor ice-house sign, which hangs in the yard at X = −20.86 m. The tests apply to those screens and times. Other openings, including the long side windows at the repair loft, are outside this comparison.

## Reproduce

Run from the project root with Python, Pillow, Playwright and Chrome. The first two lines of capture use the two locally served releases. To validate the archive offline, run just the final three commands. Add `--screenshots` to the viewer check for scratch previews.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/drydock_views.py before --url http://127.0.0.1:5081
python -B game/qa/drydock_views.py after --url http://127.0.0.1:7241
python -B game/qa/drydock_views.py compare
python -B game/qa/drydock_chart.py
python -B game/qa/drydock_views.py verify
python -B game/qa/drydock_chart.py --verify
python -B game/qa/drydock_viewer.py
```

The [viewer checks](viewer.json) cover both 1200 × 900 and 320 × 568. They verify every pair, its full-resolution image links, exact overlay pixels and synchronized controls without network access.
