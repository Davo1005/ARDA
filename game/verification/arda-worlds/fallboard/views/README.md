# Fallboard · Frostwheel market turn

A2 starts the final leg at step 153 in Fallboard and at step 157 in Windlass. The Amber player reaches the opposing end of the route at 10,877 ms in Fallboard and 10,982 ms in Windlass, a gain of 105 ms. The server traces use the same 137 route points and the same repeating intervals of 43, 2, 63, 3, 71, 36, 100 and 5 ms. Neither run records wall contact.

[Viewer](../index.html) · [Measurements](comparison.json) · [Windlass trace](../traces/before-100.json.gz) · [Fallboard trace](../traces/after-100.json.gz) · [Frame data](frames.js)

## From the ledge to the finish

Crouching Cyan observer C1 watches A2 from three fixed positions. The ledge view at step 93 matches exactly. The first movement difference occurs at step 147. In the four views of the market turn, A2 faces down the return street earlier in Fallboard. At step 158 the two positions are 752 mm apart. The last three views look across the street toward the finish.

Step numbers start at zero. The clock includes the completed step. Separation is the horizontal distance between the two A2 positions. Each pixel count links to a lossless 640 × 360 frame, Windlass first.

| Step | Time | Separation | WebGL target pixels | Canvas target pixels |
|---:|---:|---:|---|---|
| 93 | 3,771 ms | 0.000 mm | [10,249](before/webgl-1.webp) → [10,249](after/webgl-1.webp) | [9,980](before/canvas-1.webp) → [9,980](after/canvas-1.webp) |
| 153 | 6,182 ms | 187.798 mm | [10,848](before/webgl-2.webp) → [10,494](after/webgl-2.webp) | [10,557](before/canvas-2.webp) → [10,180](after/canvas-2.webp) |
| 155 | 6,248 ms | 69.476 mm | [10,308](before/webgl-3.webp) → [9,199](after/webgl-3.webp) | [10,094](before/canvas-3.webp) → [8,985](after/canvas-3.webp) |
| 157 | 6,355 ms | 350.167 mm | [9,997](before/webgl-4.webp) → [10,991](after/webgl-4.webp) | [9,754](before/canvas-4.webp) → [10,708](after/canvas-4.webp) |
| 158 | 6,455 ms | 751.587 mm | [8,789](before/webgl-5.webp) → [9,612](after/webgl-5.webp) | [8,550](before/canvas-5.webp) → [9,341](after/canvas-5.webp) |
| 269 | 10,877 ms | 247.954 mm | [10,249](before/webgl-6.webp) → [9,586](after/webgl-6.webp) | [9,953](before/canvas-6.webp) → [9,318](after/canvas-6.webp) |
| 270 | 10,977 ms | 21.047 mm | [8,075](before/webgl-7.webp) → [8,068](after/webgl-7.webp) | [7,870](before/canvas-7.webp) → [7,843](after/canvas-7.webp) |
| 271 | 10,982 ms | 29.082 mm | [8,605](before/webgl-8.webp) → [8,067](after/webgl-8.webp) | [8,399](before/canvas-8.webp) → [7,844](after/canvas-8.webp) |

The last route point lies at X −8 and Z −18.8. The physical spawn is 200 mm farther along at Z −19. The server registers arrival when the route cursor reaches 137 and the target clears. Fallboard registers at step 269, 30.243 mm from the last route point. Its speed has reached zero and its movement flag clears at step 270. Steps 270 and 271 continue the recorded physics without new movement input. At step 270 Windlass passes within 9.196 mm of the point and registers one step later.

A2 is the Fitter with equipment slot 19. The game samples the complete movement history for limb phase and stride. C1 is a camera in this replay of one server visitor. Each pair fixes the position and bearing of the observer, the simulation time and the renderer. The arena frames omit the observer's hands and HUD. All 16 backgrounds match when A2 is removed.

WebGL counts visible target pixels after depth testing, excluding boot shadows. Canvas counts target pixels closer than the empty scene. Both include the held item. `onBody` counts pixels in that mask whose visible RGB changes. The figure's size varies with animation, angle and distance.

## Stationary cover and visibility

All 240 fixed views match across the two releases. Each renderer draws eight bearings at each of 15 standing positions. The separate actor tests use 14 lines of sight. Cyan and Amber take turns observing each other in all four combinations of standing and crouching. All 224 actor masks match. On each renderer the rival is visible in 104 of 112 poses and hidden behind the market partition in the remaining eight. These checks assess visibility. They do not establish shot outcomes.

| Observer | WebGL | Canvas |
|---|---|---|
| Cyan toward the entrance | [Market](controls/webgl-ramp-entry-c1-SS.webp) | [Market](controls/canvas-ramp-entry-c1-SS.webp) |
| Amber toward the ramp | [Ramp](controls/webgl-ramp-entry-a1-SS.webp) | [Ramp](controls/canvas-ramp-entry-a1-SS.webp) |
| Cyan toward the return street | [Street](controls/webgl-turn-street-c1-SS.webp) | [Street](controls/canvas-turn-street-c1-SS.webp) |
| Amber toward the corner | [Turn](controls/webgl-turn-street-a1-SS.webp) | [Turn](controls/canvas-turn-street-a1-SS.webp) |
| Cyan across from the last route point | [Finish](controls/webgl-watch-goal-c1-CS.webp) | [Finish](controls/canvas-watch-goal-c1-CS.webp) |
| Amber looking back across the street | [Reverse](controls/webgl-watch-goal-a1-SC.webp) | [Reverse](controls/canvas-watch-goal-a1-SC.webp) |

Only one copy of each matching control photograph is stored. The two camera records retain every position and actor sample.

| Build | Fixed views | Moving A2 |
|---|---|---|
| Windlass | [Controls](before/controls.json.gz) | [Poses](before/photographs.json.gz) |
| Fallboard | [Controls](after/controls.json.gz) | [Poses](after/photographs.json.gz) |

## Reproduce

From the project root use Python, Pillow, Playwright and Chrome. Serve Windlass on port 5081 and Fallboard on 7243 or pass `--url` for each capture. To verify offline, set the script path and run the final command. It checks the two archived traces, fixed views, actor masks, photos, decoded differences and viewer data.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/fallboard_views.py'
python -B $script before
python -B $script after
python -B $script compare
python -B $script verify
```
