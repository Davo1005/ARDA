# Salt Archive · first-person replay

Pinion and Detent matched exactly in all 18 before-and-after comparisons. Across both renderers every selected RGBA channel matched, including the first-person weapon.

The nine zero-based indices capture three groups of motion in the original 16-seat Wellmark recording. One standing Fitter carries slot 19. All fifteen bots retain their recorded positions, equipment and movement. The renderer decides which fall in view.

| Replay indices | Seconds from tape start | Camera movement |
| --- | --- | --- |
| 57, 58, 59 | 5.05–5.23 | A close wall fills the background as X moves from 6.61 to 7.70 m |
| 77, 78, 79 | 6.83–7.01 | The view opens past the edge, revealing the sun, storage banks and players |
| 82, 83, 84 | 7.27–7.45 | X decreases along Z −6.15 m |

Each frame is the full 800 × 450 opaque game canvas on High, including the sky, visible actors, any in-canvas effects and the first-person weapon. The tape contains the arguments to `ArenaView.render`. The separate web page interface, such as the room score, timer and aiming dot, falls outside that recording. No overlay was added.

## Compare

Select a renderer and the same index in `before` and `after`, such as `before/webgl-58.webp` and `after/webgl-58.webp`. Each WebGL scene uses 800 × 450. The Canvas fallback uses the game’s built-in 640 × 360 world surface and its normal final composition at 800 × 450. Comparisons pair like renderers.

The probe starts with a clean page, draws the warm-up frame and waits for first-person art and world textures just as the timing probe does. It passes all 106 frames to the renderer in order, using the supplied timestamps. Chrome runs with WebGL disabled for the software pass. No draw calls, culling tests or animation state are replaced.

`comparison.json` records the SHA-256 of the decompressed tape, the shared map revision, distinct world-renderer.js hashes, the camera metadata, raw RGBA and encoded image hashes, and the per-pair maximum channel change and changed-pixel count. Each decoded lossless WebP must match the corresponding in-browser RGBA bytes before comparison. Timing runs are separate. This evidence covers the nine selected instants and the recorded camera path.

## Repeat

Use the original Pinion and Detent player packages, Chrome, Python, Playwright and Pillow. Serve the packages on the example ports and run from the repository root.

```powershell
python game/qa/detent_views.py http://127.0.0.1:5081 http://127.0.0.1:6972 .local-check/detent-views
```
