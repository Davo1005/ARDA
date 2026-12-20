# Spindle Quay · Cyan 5 at the eastern rail

At 9,367 ms on the 99 ms clock with step 199 set to 33 ms, C5 has turned along the rail in Undertow. In Glasswing the bot still faces the observer. The positions are 256.79 mm apart. The route ends 344 ms earlier in Undertow.

| At step 217 | Glasswing | Undertow |
|---|---|---|
| WebGL | [Facing the observer](before/webgl-99-199-217.webp) | [Turning past the rail](after/webgl-99-199-217.webp) |
| Canvas | [Facing the observer](before/canvas-99-199-217.webp) | [Turning past the rail](after/canvas-99-199-217.webp) |

## Four phase-zero routes

The clock sets the second interval in the repeating sequence `3, clock, 36, 100, 5, 43, 2, 56` in milliseconds. Each run replaces one interval at the indicated zero-based step. Times include movement for the completed step. All eight runs finish without wall contact.

| Clock in ms | Step and replacement | Glasswing in ms | Undertow in ms | Saved in ms |
|---:|---|---:|---:|---:|
| 99 | 199 → 33 ms | 21,204 | 20,860 | 344 |
| 99 | 201 → 70 ms | 21,198 | 20,854 | 344 |
| 100 | 199 → 33 ms | 21,161 | 21,161 | 0 |
| 100 | 201 → 70 ms | 21,154 | 20,809 | 345 |

On the 100 ms clock, replacing step 199 leaves the arrival time unchanged. The two positions still differ by 2.37–4.08 mm across the four photographed steps. These four schedules illustrate individual outcomes from the [wider sweep](../quay/comparison.json).

## Reproduction

The [Glasswing](before.json.gz) and [Undertow](after.json.gz) traces come from the two published server assemblies. Each client replays its own full movement history for C5 with the Fitter model and slot 19. A crouching Amber observer at X 15.24, Z 2.97 watches from the same angle in every frame. The game renders the world and actor without HUD or observer hands.

The [measurements](comparison.json) and [viewer data](frames.js) pair steps 215, 216, 217 and 220 in each renderer. Each pair shares the same elapsed time and the same actor-free background. The lossless 640 × 360 images show normal game colours. The separate [before](before/photographs.json.gz) and [after](after/photographs.json.gz) masks measure visible equipped actor pixels. The smallest silhouette covers 8,879 pixels. The changed count includes any RGB difference between the two photographs. Strong changes have at least one channel differing by 32 or more.

From the repository root, run `python -B game/qa/undertow_loft.py verify` to check the archived timings, images, masks and viewer data offline. With both publications available locally, run `capture` then `compare` in place of `verify`. Use `--before` and `--after` for publication paths and `--before-url` and `--after-url` for the corresponding servers. Capture uses .NET 10, Playwright with Chrome, and Pillow.
