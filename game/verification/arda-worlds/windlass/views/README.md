# Windlass · Spindle Quay ramp

C5 first changes pace at step 204 near the end of railing 40. At step 209 the cyan player faces the observer in Windlass and still has their back to the observer in Eyelet. At step 420 the two positions are 1.46 m apart at the foot of the stairs. Both routes reach the loft without wall contact. Windlass arrives 345 ms sooner on this clock, at 20,839 ms.

[Viewer](../index.html) · [Measurements](comparison.json) · [Eyelet trace](../traces/before.json.gz) · [Windlass trace](../traces/after.json.gz) · [Frame data](frames.js)

## Three stationary views of C5

A crouching Amber observer watches six steps from beside the ramp, one from beside the lower incline and one from the kitchen facing the stairs. Each pair fixes the camera, bearing, renderer and elapsed time. The numbers link to the original 640 × 360 arena frames, Eyelet first. Separation measures the horizontal distance between the two recorded C5 positions. Step numbers start at zero. Each time includes the completed step.

| Step | Time | Separation | WebGL target pixels | Canvas target pixels |
|---:|---:|---:|---|---|
| 203 | 8,864 ms | 0.000 mm | [9,727](before/webgl-1.webp) → [9,727](after/webgl-1.webp) | [9,526](before/canvas-1.webp) → [9,526](after/canvas-1.webp) |
| 204 | 8,869 ms | 0.377 mm | [9,745](before/webgl-2.webp) → [9,746](after/webgl-2.webp) | [9,541](before/canvas-2.webp) → [9,539](after/canvas-2.webp) |
| 206 | 8,914 ms | 37.554 mm | [9,530](before/webgl-3.webp) → [9,369](after/webgl-3.webp) | [9,342](before/canvas-3.webp) → [9,168](after/canvas-3.webp) |
| 209 | 9,073 ms | 193.662 mm | [9,743](before/webgl-4.webp) → [11,021](after/webgl-4.webp) | [9,522](before/canvas-4.webp) → [10,770](after/canvas-4.webp) |
| 211 | 9,209 ms | 188.070 mm | [10,868](before/webgl-5.webp) → [12,091](after/webgl-5.webp) | [10,590](before/canvas-5.webp) → [11,833](after/canvas-5.webp) |
| 218 | 9,454 ms | 343.836 mm | [11,245](before/webgl-6.webp) → [11,848](after/webgl-6.webp) | [11,004](before/canvas-6.webp) → [11,496](after/canvas-6.webp) |
| 240 | 10,353 ms | 253.105 mm | [13,784](before/webgl-7.webp) → [16,898](after/webgl-7.webp) | [13,539](before/canvas-7.webp) → [16,614](after/canvas-7.webp) |
| 420 | 18,184 ms | 1,457.354 mm | [8,684](before/webgl-8.webp) → [4,758](after/webgl-8.webp) | [8,434](before/canvas-8.webp) → [4,605](after/canvas-8.webp) |

All 16 empty backgrounds match. The occupied scenes match at step 203. At step 204, 369 WebGL pixels and 175 Canvas pixels change. Only 23 and 30, respectively, change by 32 or more levels in any RGB channel.

The speed advantage shifts during the turn. Windlass moves at 2.220 m/s at step 209 while Eyelet moves at 0.900 m/s. At step 211 those speeds are 0.968 and 2.618 m/s. At step 420 the Windlass figure appears smaller because it has already moved away from the kitchen toward the stairs.

C5 uses the Fitter model and equipment slot 19. The game samples every recorded movement for limb phase and stride. The A1 observer is a replay camera inserted into the published game scene. The server trace tracks a single visitor. Hands and HUD are omitted. WebGL counts target pixels whose alpha survives depth testing, excluding boot shadows. Canvas counts target pixels closer than the empty scene. Both include the held item. `onBody` counts the subset with a visible RGB change. The figures vary with angle, distance, animation and occlusion.

## Visibility and cover

Each of 10 lines of sight is tested in both directions. Cyan and Amber take turns observing each other in every standing and crouching combination. All 160 actor masks match between builds. Each renderer sees a rival in 68 of 80 cases. Wall 6 blocks all eight angles across it. Cover 84 blocks four more with a crouching observer. With the observer standing and the rival crouching, only a narrow sliver of headgear appears above the cover. All 80 WebGL poses have target pixels when scene occlusion is disabled.

| Fixed view | WebGL | Canvas |
|---|---|---|
| Both crouching at rail 40 | [Through the rails](controls/webgl-left-inside-c1-CC.webp) | [Through the rails](controls/canvas-left-inside-c1-CC.webp) |
| Cyan stands opposite standing Amber | [Above cover](controls/webgl-west-east-c1-SS.webp) | [Above cover](controls/canvas-west-east-c1-SS.webp) |
| Cyan crouches opposite standing Amber | [Hidden](controls/webgl-west-east-c1-CS.webp) | [Hidden](controls/canvas-west-east-c1-CS.webp) |
| Amber stands opposite crouching Cyan | [72 pixels](controls/webgl-west-east-a1-SC.webp) | [66 pixels](controls/canvas-west-east-a1-SC.webp) |
| Across the approach | [Ramp](controls/webgl-near.webp) | [Ramp](controls/canvas-near.webp) |
| Toward the workshop | [Entrance](controls/webgl-watch.webp) | [Entrance](controls/canvas-watch.webp) |
| Looking uphill | [Slope](controls/webgl-inside.webp) | [Slope](controls/canvas-inside.webp) |
| Looking downhill | [Quay](controls/webgl-bridge.webp) | [Quay](controls/canvas-bridge.webp) |

The environment check uses 12 standing positions and eight headings per position. All 192 paired views match with airborne rain and again with rain strokes disabled. On each renderer rain changes 91 views. Matching control photographs share a single file. These tests describe what the renderer displays. They do not establish whether a shot would hit.

| Build | Directional views and masks | Cover examples | Moving C5 |
|---|---|---|---|
| Eyelet | [Sectors](before/sectors.json.gz) | [Sight](before/sight.json.gz) | [Poses](before/photographs.json.gz) |
| Windlass | [Sectors](after/sectors.json.gz) | [Sight](after/sight.json.gz) | [Poses](after/photographs.json.gz) |

## Reproduce

Run from the project root with Python, Pillow, Playwright and Chrome. Serve Eyelet on port 5081 and Windlass on 7242 or specify `--url` for each capture. For offline verification run the final command after setting the script path. It validates the archived traces, masks, image hashes, decoded pixel comparisons and viewer records.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/windlass_views.py'
python -B $script before
python -B $script after
python -B $script compare
python -B $script verify
```
