# Starboard · Market ramp visibility

In the [Armenian comparison](../index.html), select frame 11. The observer is standing at X −15.3, Z −8.9 and the rival is crouched at X −13.2, Z −7.1. The top of the shield now covers less of the rival. On the reverse view from the street, part of a head becomes visible above the shield at eight blocked angles. The room still stops those shots.

[Mask comparison](comparison.json) · [Room and route checks](../routes/) · [Filigree readings](before/data.json.gz) · [Starboard readings](after/data.json.gz) · [Filigree close views](before/focus.json.gz) · [Starboard close views](after/focus.json.gz)

## Angle 11

Each cell gives the number of pixels covered by the rival in Filigree and Starboard. WebGL here uses smoothing off. The photos are lossless 360 × 204 frames. The standing observer looks horizontally at the rival, so 2× magnification crops much of the lower body.

| Time and view | WebGL | Canvas |
|---|---|---|
| Fixed, 1× | [1,605](before/webgl-1-still.webp) → [1,654](after/webgl-1-still.webp) | [1,551](before/canvas-1-still.webp) → [1,595](after/canvas-1-still.webp) |
| Fixed, 2× | [1,008](before/webgl-2-still.webp) → [1,201](after/webgl-2-still.webp) | [985](before/canvas-2-still.webp) → [1,163](after/canvas-2-still.webp) |
| Moving, 1× | [1,606](before/webgl-1-north-11-1-SC.webp) → [1,655](after/webgl-1-north-11-1-SC.webp) | [1,552](before/canvas-1-north-11-1-SC.webp) → [1,596](after/canvas-1-north-11-1-SC.webp) |
| Moving, 2× | [1,008](before/webgl-2-north-11-1-SC.webp) → [1,201](after/webgl-2-north-11-1-SC.webp) | [989](before/canvas-2-north-11-1-SC.webp) → [1,169](after/canvas-2-north-11-1-SC.webp) |

The [sequence](frames.js) follows the observer along the slope from X −14.3 to −15.9 at 3 m/s. Positions are 100 mm apart, two 60 Hz ticks per frame. Both actors turn toward each other. The rival stays crouched on the street. Frame 11 occurs 333 ms into the walk, at animation time 4,833.33 ms. The stationary photographs use 4,500 ms. Idle movement can change a few pixels.

The first eleven samples are clear. Samples 12 through 17 face blocker 79. The [last open millimetre](after/webgl-1-clear.webp) is at X −15.395. The [next millimetre](after/webgl-1-blocked.webp) is at X −15.396. The two shots can look almost identical. Whether the room accepts a shot depends on the path to the recipient. The separate edge test includes all four stance pairs and both directions at 11 one-millimetre steps, from −15.390 through −15.400.

## Blocked views

For each display setting, 222 of 1,248 blocked views show more of the rival at 1×. Eight of those views previously had no rival pixels. At `north-34-0-CS`, a crouched observer at the foot of the ramp looks up toward a standing rival. The new fragment is at the very top of the picture. In WebGL it occupies 32 pixels within X 174–185 and Y 0–2. At 2× only one target pixel registers on both builds in WebGL. Canvas has none at 2×.

| Position 34 | WebGL | Canvas |
|---|---|---|
| 1× | [0](before/webgl-1-fragment.webp) → [32](after/webgl-1-fragment.webp) | [0](before/canvas-1-fragment.webp) → [23](after/canvas-1-fragment.webp) |
| 2× | [1](before/webgl-2-fragment.webp) → [1](after/webgl-2-fragment.webp) | [0](before/canvas-2-fragment.webp) → [0](after/canvas-2-fragment.webp) |

The [isolated mesh test](parts.json.gz) identifies the fragment at positions 34 through 41. Drawing only the head reproduces the full target mask in all 24 readings, including exact WebGL colour differences. Hiding the head leaves no visible target pixels even with equipment. At 34 the brim alone covers 28 WebGL and 19 Canvas pixels. These passes overlap. The area of an isolated part cannot be added to that of the head. All 24 observations are geometric controls.

## Coverage and limits

The [Tideguard controls](../../tideguard/sight/) include 1,360 stationary directions and 368 uphill and gallery views. Filigree reproduced all 5,184 mask hashes across WebGL without smoothing, WebGL with smoothing and Canvas. Both publications also repeat the 112 clear directions and all 48 blocked room tests at 2×. The 24 accepted room shots retain identical masks at both magnifications. The 368 moving ramp controls retain their masks at 1×.

| Display | Clear masks larger at 1× | Additional pixels at 1× | Clear masks larger at 2× | Additional pixels at 2× |
|---|---:|---:|---:|---:|
| WebGL | 14 | 1,374 | 14 | 5,361 |
| WebGL with smoothing | 12 | 1,404 | 14 | 5,454 |
| Canvas | 12 | 1,335 | 13 | 5,280 |

No clear mask gets smaller. The sums compare the same 112 views in each column. A change in alpha or pixel location can leave the total area constant. The WebGL mask counts nonzero target alpha against scene depth, including held equipment and excluding boot shadows. Canvas counts pixels where target geometry is closer than the previous scene depth. The `onBody` number counts mask pixels where adding the target also changes RGB. A few visible pixels do not imply the rival can be recognized.

## Repeat

Run from the project root with Python, Pillow, Playwright and Chrome. Serve Filigree on 5081 and Starboard on 7240 or supply `--url`. The isolated parts run uses only browser-local overrides. The last command verifies archived readings, part masks, controls, the 168 decoded photographs and the viewer data offline.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/starboard_sight.py'
python -B $script before
python -B $script after
python -B game/qa/starboard_sight_parts.py
python -B $script compare
python -B $script verify
```
