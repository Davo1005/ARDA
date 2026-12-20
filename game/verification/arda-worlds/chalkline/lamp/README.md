# Chalkline · The clinic lamp from both approaches

The porters’ chalk marks the west posts and the top and foot rails. Orange on the east posts recalls the automated checkpoint lock. The lamp keeps its 632 vertices and 310 faces. Only 72 material assignments change. Both openings retain their shape.

From a distance the bands remain a small detail. At step 338 on 360 × 204 WebGL, A1 sees 37 changed pixels and six with a difference of 32 or more in an RGB channel. The first [post-only trial](../../fairlead/lift/) reached zero at that threshold. C6 sees 709 changed pixels and 553 strong differences. The published scene reproduces all 30 C6/A1 photographs and 600 equipped mask readings from the [band trial](../../fairlead/lift/paint/).

## Paired game frames

Each pair shows Fairlead followed by Chalkline. Counts in the links measure visible pixels of the equipped rival after depth testing. The normal game photographs omit the observer’s hands and HUD. No diagnostic colours are applied.

| Observer → rival | Step | 800 × 450 WebGL | 360 × 204 WebGL | 640 × 360 Canvas |
|---|---:|---|---|---|
| C6 → A1 | 338 | [121](before/webgl-c6-a1-338.webp) → [121](after/webgl-c6-a1-338.webp) | [37](before/narrow-c6-a1-338.webp) → [37](after/narrow-c6-a1-338.webp) | [75](before/canvas-c6-a1-338.webp) → [75](after/canvas-c6-a1-338.webp) |
| A1 → C6 | 338 | [137](before/webgl-a1-c6-338.webp) → [137](after/webgl-a1-c6-338.webp) | [30](before/narrow-a1-c6-338.webp) → [30](after/narrow-a1-c6-338.webp) | [90](before/canvas-a1-c6-338.webp) → [90](after/canvas-a1-c6-338.webp) |
| C7 → A2 | 125 | [27](before/webgl-c7-a2-125.webp) → [27](after/webgl-c7-a2-125.webp) | [6](before/narrow-c7-a2-125.webp) → [6](after/narrow-c7-a2-125.webp) | [10](before/canvas-c7-a2-125.webp) → [10](after/canvas-c7-a2-125.webp) |
| A2 → C7 | 125 | [16](before/webgl-a2-c7-125.webp) → [16](after/webgl-a2-c7-125.webp) | [4](before/narrow-a2-c7-125.webp) → [4](after/narrow-a2-c7-125.webp) | [10](before/canvas-a2-c7-125.webp) → [10](after/canvas-a2-c7-125.webp) |

The four-pixel result is specific to A2 looking at C7 on unsmoothed narrow WebGL at the native position. All four pixels differ from the empty scene in both releases. The sum of their strongest RGB channel differences changes from 192 to 191. With 20 Hz motion sampling the same rival covers three pixels in both releases. This test cannot establish whether a person recognizes the target on a phone.

The [48 paired views](frames.js) cover assignment AB with both observers, at C6/A1 steps 329, 334, 338, 340 and 349 and C7/A2 steps 125, 126 and 130. Each observer aims at the rival’s recorded position. The rival keeps its own direction of travel. The frames use the native 60 Hz positions with the client’s gait animation. The box in each record bounds the difference from the actor-free image. Changed and strong counts compare the two occupied photographs.

## Visibility during motion

The replay uses the [Glasswing room samples](../../glasswing/routes/glass.json.gz) in both directions and on assignments AB and BA. Steps 327–351 and 123–132 give 280 observations per setting after the 20 Hz and native passes. The 224 successful shot controls come from [Filigree](../../filigree/routes/post.json.gz) and [Northreed](../../northreed/routes/supplement.json.gz). Each appears in both motion passes, adding 448 readings per setting. The tests repeat with held equipment visible and hidden.

All 5,824 paired depth-mask hashes match. All 3,584 successful-shot readings retain a visible target. The 20 zero masks across the motion checks occur at step 123 in both builds. WebGL uses nonzero target alpha after depth testing with boot shadows suppressed. Canvas uses target depth against the scene without the target.

Paint can change the colour contrast at a silhouette’s edge. The following counts compare how many pixels inside each mask differ from the image without the target. Each row covers 728 views. Columns show equipped and then equipment hidden.

| Setting | Fewer colour-visible pixels | Same | More | Largest decrease |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 2 / 2 | 726 / 726 | 0 / 0 | 3 / 3 |
| WebGL 360 × 204 | 2 / 2 | 724 / 724 | 2 / 2 | 1 / 1 |
| WebGL 360 × 204 with smoothing | 80 / 88 | 570 / 554 | 78 / 86 | 3 / 4 |
| Canvas 640 × 360 | 2 / 2 | 726 / 726 | 0 / 0 | 1 / 1 |

The largest decrease is four pixels with smoothing and equipment hidden. In the occupied A3 to C6 sight line at step 398, 137 pixels become 133 while all 140 depth-mask pixels remain. At step 435, 170 become 166. No previously colour-visible target disappears.

## Verify

[Comparison](comparison.json) · [Fairlead readings](before.json.gz) · [Chalkline readings](after.json.gz) · [Fairlead cameras](before-photos.json.gz) · [Chalkline cameras](after-photos.json.gz)

From the repository root with Python, Pillow and Playwright installed, run `python -B game/qa/chalkline_lamp.py verify` offline. The check validates the recordings, 96 lossless WebP files, native camera positions, depth and colour results, material changes and viewer data.

For fresh captures, serve Fairlead on port 5081 and Chalkline on 7248 with Chrome available. Run the script with `before`, then `after`, then `compare`. Override the addresses with `--url`. Use `--only photos` or `--only masks` to repeat one pass.
