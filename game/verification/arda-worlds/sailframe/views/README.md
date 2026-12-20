# Sailframe · the workshop doorway

[Paired captures](comparison.json) · [Capture test](../../../../qa/sailframe_views.py) · [Rain isolation](../../../../qa/drydock_rain.js)

Freewheel and Sailframe rendered the same seven Spindle Quay scenes in Chrome at 800 × 450 and 360 × 204. All 28 pairs matched exactly. Each row of the manifest has independent `before` and `after` measurements. Identical captures share a single lossless WebP. Compare the same renderer across releases. Canvas and WebGL differ in shading and antialiasing.

| Camera | Canvas 800 | WebGL 800 | Canvas 360 | WebGL 360 |
|---|---|---|---|---|
| Threshold, Amber 2 at the stairs | [View](canvas-800-entry.webp) | [View](webgl-800-entry.webp) | [View](canvas-360-entry.webp) | [View](webgl-360-entry.webp) |
| Inside, Cyan 4 by the railing | [View](canvas-800-return.webp) | [View](webgl-800-return.webp) | [View](canvas-360-return.webp) | [View](webgl-360-return.webp) |
| Looking out at the clock tower | [View](canvas-800-door.webp) | [View](webgl-800-door.webp) | [View](canvas-360-door.webp) | [View](webgl-360-door.webp) |
| Amber on the bridge | [View](canvas-800-amber.webp) | [View](webgl-800-amber.webp) | [View](canvas-360-amber.webp) | [View](webgl-360-amber.webp) |
| Cyan on the bridge | [View](canvas-800-cyan.webp) | [View](webgl-800-cyan.webp) | [View](canvas-360-cyan.webp) | [View](webgl-360-cyan.webp) |
| Dry stairwell | [View](canvas-800-stairs.webp) | [View](webgl-800-stairs.webp) | [View](canvas-360-stairs.webp) | [View](webgl-360-stairs.webp) |
| Outside, facing the shed | [View](canvas-800-outside.webp) | [View](webgl-800-outside.webp) | [View](canvas-360-outside.webp) | [View](webgl-360-outside.webp) |

## Reading the checks

The test uses the live map, normal player models and full weather detail. Two shots reuse the [recorded approaches](../../breakwater/views/comparison.json) of Amber 2 and Cyan 4 at 16,618 and 28,310 ms. The two bridge setups keep a standing opponent outdoors with the observer inside and their held device visible. All camera positions passed the floor and wall check.

At the same clock time the harness renders a dry reference by suppressing only the rain stroke, then captures the game with weather enabled. A separate dry render without the actor isolates the silhouette. The `wet`, `dry`, `background` and `mask` fields are SHA-256 hashes of the pixel arrays or the binary actor mask. The `sha256` next to `file` covers the compressed image. The stored frame always shows the ordinary game output.

* The two rail shots and the empty stairwell stayed dry. At 800 × 450, both renderers showed 284 rain pixels through the open door. In all three outward doorway shots, every changed pixel projected through the opening. The exposed yard retained 737 Canvas and 736 WebGL rain pixels.
* All 16 actor masks matched their earlier versions. Every actor retained at least 1,268 pixels with a channel difference of 32 or more against the dry background. Rain crosses the outdoor opponents. At 800 × 450 that overlap was 12 pixels for each team on both renderers. The centre aiming area stayed clear.
* The map revision changed from `d02d67c8` to `8cc41466`. The software renderer changed from `bcda1b42` to `42f07e41`. Both servers supplied identical `arena.js` and `depot-renderer.js` files. Use the separate playback measurements for frame time because the visual test reads back every pixel.

## Motion and cached buffers

The [67-frame replay](motion.json) uses a single software renderer per build throughout. For each frame it compares five SHA-256 digests. These cover the presented canvas RGBA, packed colour and depth including the two extra sample planes in the aiming area, plus cached static colour and depth. All five matched on all 67 frames. The report stores the identical sequence once with an independent checksum from each capture.

* At the threshold and looking out, eight yaw values per size produced 32 moving-camera frames. Each view also repeated 1× → 2× → 1×, 800 → 360 → 800 pixels wide, and a stance change with the game’s Control key helper. Both views returned to the original buffers in every case.
* The next three frames removed, restored and removed Amber 2. The depth and colour of the occupied scene changed while the cached background remained identical. No residual player pixels appeared in the second empty frame.
* The last 18 frames replayed Amber 2 climbing the stairs at recorded steps 333–350. The active player camera used the game’s movement blending. Eye height went from 4.53 to 6.98 metres.
* The 800 × 450 output uses a 640 × 360 software surface. With its extra aiming samples each layer holds 246,600 values. The 360 × 204 output holds 78,642 per layer. Across the replay that gives 13,498,956 positions in each packed layer and 18,961,920 displayed pixels per build.

## Repeat

Run from the repository root with Python 3.10+, Pillow, Playwright and Chrome. Supply the two published server URLs before switching the local game. The final command checks the saved report, image hashes, pixel data and camera inputs offline.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/sailframe_views.py before --url http://127.0.0.1:5081
python -B game/qa/sailframe_views.py after --url http://127.0.0.1:7240
python -B game/qa/sailframe_views.py compare
python -B game/qa/sailframe_views.py verify
```
