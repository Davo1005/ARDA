# Tiller · Spindle Quay east loft

At step 429, C5 briefly stops beside wall 22 in Starboard. In Tiller the bot turns toward the stairs at 1.213 m/s. At 21,184 ms C5 has reached the upper room in Tiller. The Starboard run takes another 105 ms. Both finish without wall contact.

[Comparison and checks](comparison.json) · [Starboard trace](../traces/before.json.gz) · [Tiller trace](../traces/after.json.gz) · [Viewer data](frames.js)

## Eight moments from the same clock

The cameras belong to crouching Amber observer A1. Each pair uses the same position, bearing, time and renderer. The observer watches the lower bend, the foot of the stairs, the landing and the arrival from across the upper floor. Click the pixel counts for the original 640 × 360 photographs.

| C5 step | End time | Separation | WebGL target pixels | Canvas target pixels |
|---:|---:|---:|---|---|
| 417 | 18,043 ms | 0.000 mm | [8,848](before/webgl-1.webp) → [8,848](after/webgl-1.webp) | [8,678](before/canvas-1.webp) → [8,678](after/canvas-1.webp) |
| 427 | 18,524 ms | 0.000 mm | [6,178](before/webgl-2.webp) → [6,178](after/webgl-2.webp) | [5,970](before/canvas-2.webp) → [5,970](after/canvas-2.webp) |
| 428 | 18,529 ms | 0.497 mm | [5,562](before/webgl-3.webp) → [5,564](after/webgl-3.webp) | [5,431](before/canvas-3.webp) → [5,428](after/canvas-3.webp) |
| 429 | 18,572 ms | 40.610 mm | [5,651](before/webgl-4.webp) → [5,639](after/webgl-4.webp) | [5,487](before/canvas-4.webp) → [5,475](after/canvas-4.webp) |
| 431 | 18,630 ms | 67.533 mm | [5,307](before/webgl-5.webp) → [5,155](after/webgl-5.webp) | [5,177](before/canvas-5.webp) → [5,019](after/canvas-5.webp) |
| 433 | 18,733 ms | 88.156 mm | [5,177](before/webgl-6.webp) → [4,845](after/webgl-6.webp) | [5,034](before/canvas-6.webp) → [4,705](after/canvas-6.webp) |
| 450 | 19,459 ms | 17.956 mm | [11,587](before/webgl-7.webp) → [12,454](after/webgl-7.webp) | [11,313](before/canvas-7.webp) → [12,196](after/canvas-7.webp) |
| 490 | 21,184 ms | 404.595 mm | [15,719](before/webgl-8.webp) → [11,971](after/webgl-8.webp) | [15,382](before/canvas-8.webp) → [11,701](after/canvas-8.webp) |

Positions are horizontal distances between the two C5 centres. At step 428 only 13 WebGL and 22 Canvas pixels change by at least 32 levels in an RGB channel. At step 429 those counts rise to 1,200 and 1,594. At step 490 the bot in Tiller is farther from the observer, so the image shows a smaller figure.

The frame index starts at zero. The time in each row includes the completed step. C5 is the Fitter in cyan roster position five, with equipment slot 19. Each replay uses the recorded feet, yaw, speed flags and stance. The game's rival animation samples all recorded movements for limb phase and stride. The same pose is then rendered alone and with the full scene. Photographs use the normal arena render without the observer's hands or HUD. The image without C5 matches across each pair. The first two pairs match even with C5 in frame.

WebGL counts target pixels with nonzero alpha after scene depth testing and suppresses boot shadows in that measurement. Canvas counts target pixels nearer than the empty scene. Both include the held item. The `onBody` reading counts those pixels whose visible RGB also changes. The direction, animation and camera distance can all affect the visible area.

## Controls

[Starboard records](before/sectors.json.gz) · [Tiller records](after/sectors.json.gz) · [Starboard photos and poses](before/photographs.json.gz) · [Tiller photos and poses](after/photographs.json.gz)

All 340 paired weather checks match. At each resolution and on each renderer the test covers nine standing positions, each facing eight directions, seven earlier Sailframe views and six additional sheltered actor views. The weather pass draws each frame with and without airborne rain at the same time. Of 85 cameras, 67 are sheltered. In 23 sheltered views the rain outside remains visible through a door or window. Every changed pixel in these sheltered views projects into the appropriate opening. Rain covers no measured actor pixels on the six additional indoor views. The two outdoor rival controls at the doorway deliberately allow rain across the figure.

| 800 × 450 control | WebGL | Canvas |
|---|---|---|
| Bridge toward the loft | [Approach](controls/webgl-approach.webp) | [Approach](controls/canvas-approach.webp) |
| Kitchen looking back | [Threshold](controls/webgl-threshold.webp) | [Threshold](controls/canvas-threshold.webp) |
| Rival inside | [Sheltered](controls/webgl-indoors.webp) | [Sheltered](controls/canvas-indoors.webp) |
| Rival beyond the door | [Outside](controls/webgl-outdoors.webp) | [Outside](controls/canvas-outdoors.webp) |

The 160 stationary masks also match. Ten pairs of stations are viewed in both directions in all four standing and crouching combinations. Each renderer sees a rival in 76 of 80 views. Four downhill angles crop the rival entirely below the horizontal camera even with scene depth removed. These are the upper observer looking toward the base from halfway up in CC, SC and SS, and looking toward the middle of the stairs from the top in SC. The letters give observer and rival stance in that order. The motion photographs retain visible targets in both releases. These views measure rendering only. The recordings use a single moving visitor.

## Reproduce

Use Python, Pillow, Playwright and Chrome from the project root. Serve Starboard on port 5081 and Tiller on port 7240. The capture commands can use other origins via `--url`. The last command checks the two archived traces, scene controls, decoded image comparisons and viewer records offline.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/tiller_views.py'
python -B $script before
python -B $script after
python -B $script compare
python -B $script verify
```
