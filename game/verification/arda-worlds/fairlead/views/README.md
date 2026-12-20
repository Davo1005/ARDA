# Spindle Quay · Cyan 5 at rail 40

Undertow records one wall contact at step 209 on each of the 38 and 63 ms runs. Fairlead clears the corner on both. The neighboring 37 and 64 ms runs produce identical movement traces in both builds. Arrival times stay the same in all four comparisons.

## Step 209

Entries show Undertow first and Fairlead second. Pixel counts link to the original game frames. Clearance measures the horizontal distance from C5's center to the collision box of rail 40 expanded by the 0.45 m player radius on both axes. The server's cumulative contact count records the impact independently of how close the actor appears to the rail.

| Replacement in ms | Elapsed ms | Clearance in mm | Arrival in ms | WebGL actor pixels | Canvas actor pixels |
|---:|---:|---:|---:|---|---|
| 37 | 9,063 | 78.218 → 78.218 | 21,038 → 21,038 | [9,084](before/webgl-37-209.webp) → [9,084](before/webgl-37-209.webp) | [8,874](before/canvas-37-209.webp) → [8,874](before/canvas-37-209.webp) |
| 38 | 9,064 | 0.000 → 78.156 | 21,039 → 21,039 | [8,883](before/webgl-38-209.webp) → [9,049](after/webgl-38-209.webp) | [8,697](before/canvas-38-209.webp) → [8,859](after/canvas-38-209.webp) |
| 63 | 9,089 | 0.000 → 65.741 | 21,064 → 21,064 | [8,608](before/webgl-63-209.webp) → [8,714](after/webgl-63-209.webp) | [8,439](before/canvas-63-209.webp) → [8,531](after/canvas-63-209.webp) |
| 64 | 9,090 | 64.685 → 64.685 | 21,065 → 21,065 | [8,712](before/webgl-64-209.webp) → [8,712](before/webgl-64-209.webp) | [8,511](before/canvas-64-209.webp) → [8,511](before/canvas-64-209.webp) |

## Matched views

The repeating intervals are `3, 97, 36, 100, 5, 43, 2, 56` ms. Phase 2 starts on the third interval. Reference 198 therefore replaces the 2 ms interval at zero-based step 196. C5 faces the direction of movement and follows the same planned route in both builds. The [Undertow](before.json.gz) and [Fairlead](after.json.gz) traces include every completed step through arrival.

Each client replays the full gait history of the equipped Fitter model using slot 19. A crouching Amber observer watches from X 15.24, Z 2.97. The lossless 640 × 360 photographs show the game scene without the observer's hands or HUD. A second observer at X 9.06, Z 1.43 checks visibility from the market side through actor masks. At least 8,439 actor pixels remain visible from the first camera and 8,640 from the second across these samples.

The [viewer](frames.js) and [comparison](comparison.json) cover steps 208, 209, 210, 212, 215 and 217 in WebGL and Canvas. All 48 pairs match in elapsed time and background with the actor removed. 28 pairs share a file because the two decoded images are identical. The changed count covers any RGB difference. Strong changes have an absolute difference of at least 32 in one channel.

[Clearances and minimum visible pixels](readability.json) · [Undertow masks](before/photographs.json.gz) · [Fairlead masks](after/photographs.json.gz)

## Reproduce

From the repository root, run `python -B game/qa/fairlead_views.py verify` to check the recorded steps, timings, contact counts, masks, image hashes, pixel differences and viewer data offline. The Python tools use Pillow and Playwright. A fresh capture also needs .NET 10 and Chrome. Run the same script with `before` and `after` while serving the corresponding builds, then `compare`. Set `--publication` and `--url` to override the local build directory and server for either pass.
