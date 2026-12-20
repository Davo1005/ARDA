# Cerulean Lift · C6 and A1 across the clinic lamp

This private browser test changes only the paint on the four existing 14 mm corner posts. Porters in the resistance mark the western pair with chalk-coloured repair paint. The eastern pair carries the orange lock colour of the automated checkpoint. This is an idea for the next art pass. The published lamp still has four turquoise posts.

The [comparison](comparison.json) lists the one-line substitution in the lamp module. The two [recorded meshes](run.json.gz) have the same 632 vertices and 310 faces in the same order. Exactly 24 faces change material. Both glass openings, the five enamel rails and uprights, the street emblems and the light remain in place.

## Original frames at step 340

Each link opens a lossless game frame from assignment AB. The final two columns count pixels with any RGB difference and with a difference of 32 or more in at least one channel.

| Observer | Renderer | Existing paint | Trial | Changed | Strong |
|---|---|---|---|---:|---:|
| C6 | 800 × 450 WebGL | [Live](live-webgl-c6-340-occupied.webp) | [Trial](trial-webgl-c6-340-occupied.webp) | 1,792 | 1,654 |
| A1 | 800 × 450 WebGL | [Live](live-webgl-a1-340-occupied.webp) | [Trial](trial-webgl-a1-340-occupied.webp) | 215 | 66 |
| C6 | 360 × 204 WebGL | [Live](live-narrow-c6-340-occupied.webp) | [Trial](trial-narrow-c6-340-occupied.webp) | 615 | 461 |
| A1 | 360 × 204 WebGL | [Live](live-narrow-a1-340-occupied.webp) | [Trial](trial-narrow-a1-340-occupied.webp) | 47 | 14 |
| C6 | 640 × 360 Canvas | [Live](live-canvas-c6-340-occupied.webp) | [Trial](trial-canvas-c6-340-occupied.webp) | 1,056 | 1,044 |
| A1 | 640 × 360 Canvas | [Live](live-canvas-a1-340-occupied.webp) | [Trial](trial-canvas-a1-340-occupied.webp) | 169 | 169 |

The west and east stripes are clearest near C6. The distant A1 view remains a limitation. At step 338 on narrow WebGL only 25 pixels change and none reaches 32. A future trial should compare a stronger contrast on that approach before using the paint as a player cue.

The [equipped rival masks](masks.json.gz) match in all 600 pairs across steps 327–351, both assignments, both viewpoints and the native and interpolated motion samples. Depth-mask hashes and counts of colour-visible rival pixels match. Minimum visible counts are 72 on standard WebGL, 20 on narrow WebGL and 49 on Canvas. Paint can still change local contrast against the rival.

## Repeat

Use `python -B game/qa/fairlead_lift.py verify` from the repository root with Pillow and Playwright installed. The offline check reads the meshes, paired masks and saved RGB difference maps for steps 329, 334, 338, 340 and 349. It also recomputes step 340 from the full photographs. Only that step is archived in full. For fresh captures use `capture --url http://127.0.0.1:5081` with Chrome and the unchanged Cerulean Lift module. The trial runs in a separate browser context using a response override for the lamp module.
