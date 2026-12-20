# Runout · Frostwheel arrival

At step 280 A2 in Tiller turns back toward the final route point. In Runout A2 keeps facing down the street and completes the route at 10,993 ms. Tiller completes at step 286, 11,244 ms, two milliseconds beyond the last matched photograph. Runout saves 251 ms.

[Measurements](comparison.json) · [Tiller trace](../traces/before-94.json.gz) · [Runout trace](../traces/after-94.json.gz) · [Viewer data](frames.js)

## Eight matched steps

All sixteen pairs use the same crouching Cyan C1 observer at X −4.45 and Z −18.44. C1 watches the grid point at X −8 and Z −18.8 from across the street. The opposing spawn itself is 200 mm farther along the street at Z −19. Each cell links to the original lossless 640 × 360 image and gives the number of target pixels.

| Step | Elapsed time | Runout phase | WebGL, Tiller → Runout | Canvas, Tiller → Runout |
|---:|---:|---|---|---|
| 278 | 10,930 ms | Approach | [10,134](before/webgl-1.webp) → [10,132](after/webgl-1.webp) | [9,901](before/canvas-1.webp) → [9,903](after/canvas-1.webp) |
| 279 | 10,990 ms | Approach | [9,882](before/webgl-2.webp) → [9,889](after/webgl-2.webp) | [9,625](before/canvas-2.webp) → [9,629](after/canvas-2.webp) |
| 280 | 10,993 ms | Arrival | [9,944](before/webgl-3.webp) → [9,860](after/webgl-3.webp) | [9,671](before/canvas-3.webp) → [9,610](after/canvas-3.webp) |
| 281 | 11,064 ms | Coasting | [8,650](before/webgl-4.webp) → [8,689](after/webgl-4.webp) | [8,432](before/canvas-4.webp) → [8,441](after/canvas-4.webp) |
| 282 | 11,100 ms | Idle | [8,161](before/webgl-5.webp) → [8,251](after/webgl-5.webp) | [7,925](before/canvas-5.webp) → [8,023](after/canvas-5.webp) |
| 283 | 11,194 ms | Idle | [8,239](before/webgl-6.webp) → [8,088](after/webgl-6.webp) | [8,046](before/canvas-6.webp) → [7,873](after/canvas-6.webp) |
| 284 | 11,199 ms | Idle | [8,200](before/webgl-7.webp) → [8,086](after/webgl-7.webp) | [8,013](before/canvas-7.webp) → [7,872](after/canvas-7.webp) |
| 285 | 11,242 ms | Idle | [8,396](before/webgl-8.webp) → [8,086](after/webgl-8.webp) | [8,177](before/canvas-8.webp) → [7,874](after/canvas-8.webp) |

Step 278 is the first change. After that two-millisecond update, the two centres differ by just 0.060 mm. At step 279 Runout is 30.603 mm beyond the last route point and Tiller is 88.263 mm beyond it. The next step records arrival in Runout. The step 280 photographs differ at 7,403 WebGL and 8,055 Canvas pixels by at least 32 levels in an RGB channel.

The five later Runout photographs use real movement updates after arrival. The harness keeps calling the same steering and physics routines with the route complete. In step 281 the bot coasts 2.65 mm before coming to rest. Its movement flag clears on step 282. The last four photographs retain the continuing idle animation. Those extra updates do not enter the travel time.

The clock repeats 3, 71, 36, 94, 5, 43, 2 and 60 ms starting at step zero. Time includes the complete movement step. The figures in the table come from the frame’s `elapsedMs` field. In each photograph the opposing player is represented by a stationary in-game camera. A2 uses the recorded feet, yaw, equipment slot 19 and Fitter model. The client's rival animation tracks each sample from spawn, with stage time starting at 4,500 ms. C1 does not participate in the recorded route simulation.

The image without the runner must match exactly within each pair. WebGL measures the target's alpha mask against scene depth without boot shadows. Canvas measures pixels where the target is closer than the preceding scene depth. Both count the held object. The `onBody` field counts mask pixels where adding the target changes visible colour. Body area can change with facing, gait and camera distance.

## Market, return and finish controls

The fixed checks cover 15 standing positions with eight headings each in both renderers. All 240 comparisons match. Fourteen station pairs then switch the observer between Cyan and Amber and try all four combinations of standing and crouching. In each renderer 104 target masks are visible. Eight remain fully hidden across the market partition. All 224 masks match between releases. These checks describe rendering along the selected lines. They do not measure which shots a multiplayer room would accept.

| Observer and location | WebGL | Canvas |
|---|---|---|
| Cyan toward the market entrance | [View](controls/webgl-ramp-entry-c1-SS.webp) | [View](controls/canvas-ramp-entry-c1-SS.webp) |
| Amber looking back toward the ramp | [View](controls/webgl-ramp-entry-a1-SS.webp) | [View](controls/canvas-ramp-entry-a1-SS.webp) |
| Cyan facing the return street | [View](controls/webgl-turn-street-c1-SS.webp) | [View](controls/canvas-turn-street-c1-SS.webp) |
| Amber back toward the market turn | [View](controls/webgl-turn-street-a1-SS.webp) | [View](controls/canvas-turn-street-a1-SS.webp) |
| Cyan watching the finish | [View](controls/webgl-watch-goal-c1-CS.webp) | [View](controls/canvas-watch-goal-c1-CS.webp) |
| Amber looking back from the finish | [View](controls/webgl-watch-goal-a1-SC.webp) | [View](controls/canvas-watch-goal-a1-SC.webp) |

The fixed photographs are shared after comparing their decoded pixels. The [Tiller controls](before/controls.json.gz) and [Runout controls](after/controls.json.gz) include every bearing and mask. The [Tiller photo readings](before/photographs.json.gz) and [Runout photo readings](after/photographs.json.gz) retain the camera and actor samples.

## Repeat

Use Python, Pillow, Playwright and Chrome from the project root. Serve Tiller on 5081 and Runout on 7240 or pass `--url` for other origins. The final command checks the archived traces, both sets of controls, the photograph hashes, image differences and viewer data offline.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/runout_views.py'
python -B $script before
python -B $script after
python -B $script compare
python -B $script verify
```
