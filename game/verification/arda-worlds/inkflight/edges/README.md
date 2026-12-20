# Coil Market · seven enclosed faces

**Keep the existing counter.** Removing those faces gave no repeatable gain over the unchanged copy on this device. Inkflight keeps all 1,654 counter triangles. The omission was confined to the Leafpress browser trial.

## Repeating the measurement

The browser reported Intel UHD Graphics 770 (0x0000A780), ANGLE over Direct3D 11, WebGL 1.0 and four samples. Both passes ran on this one GPU. A second device remains untested. [Threadwell](../../threadwell/counter.json) and Leafpress match on all 142 recorded image hashes and the five partial body counts, with the same counter source.

[Two launches](timing.json) reverse page creation order. Each presents the full build, a no-op page that filters out zero faces, and the seven-face trial. All camera sequences use the original standing 1× Soba, Bench, Watch and Rim views at High detail in 800 × 450 WebGL. Each view warms up for eight frames then rotates and reverses the order of 18 six-frame blocks. Synchronous completion includes the one-pixel readback. [Raw samples](samples.json.gz) record send time and completion time per frame in milliseconds, plus an idle readback per block.

| Trial | Frames | Median | p95 | Paired change vs full | Faster blocks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full | 864 | 10.95 | 17.8 | — | — |
| Same geometry | 864 | 9.85 | 17.6 | −0.300 | 84/144 |
| Seven faces removed | 864 | 10.45 | 17.3 | −0.375 | 84/144 |

The [direct comparison](comparison.json) pairs each six-frame median with the matching no-op median. Removal was faster in 71 of 144 blocks. The median change was +0.050 ms overall, −0.225 ms in the first run and +0.450 ms in the second. Negative values favour removal.

## What changed on screen

- The [full](full.json), [no-op](copy.json) and [isolated trial](trim.json) agree on 71 WebGL and 71 Canvas frames from [Gatefoil’s cameras](../../gatefoil/views/). They include the dining face at `soba` and kitchen face at `opposite`. Each signature hashes the browser’s base64 PNG string at 640 × 360.
- The 21 boxes contain seven faces whose four corners all lie at least 2 mm inside another solid. Removing those quads saves 14 triangles. The original and trimmed rails end at X = 51.465 m, exactly 310 mm inside the counter’s eastern limit at 51.775 m. This is space beside the shutter above the counter. The counter itself still blocks movement.
- All 400 direct and 108 offset headings accepted in [Nutfall](../../nutfall/checks/) clear opaque geometry before target entry in the full scene, isolated trim and [publication](after.json). The 72 blocked counter controls still have the same five partial views. Visibility alone does not imply a hit.
- For each partial view the observer shifts in world X by −150 through +150 mm in 50 mm steps, turning back toward the same stationary rival. These are sampled cameras with a fixed target pose. The body appears in 33 of 35 views in both renderers. Only the two counter 5 stances at −150 mm lose sight of the rival, exactly as before. The 108 accepted offsets keep native aim and retain at least 119 WebGL and 110 Canvas body pixels.
- The [movement records](full-motion.json.gz) are keyed by archived pose and optional signed offset in mm. Each row stores visible WebGL and Canvas pixel counts, then SHA-256 of the alpha and software depth-occupancy masks respectively. The 480 × 270 body and equipped masks match for every sampled view across all four pages. The asset probe removes the rival’s held model only in the body pass.

## Published workshop

The released workshop adds 893 triangles to its print-room mesh, from 430 to 1,323. The full static GPU buffer goes from 123,602 to 124,495 triangles before camera culling. The independent intersection scan counts 123,667 and 124,560 opaque triangles. That scan omits individual zero-area triangles and decals, whereas the renderer skips faces with a degenerate first triangle. The geometry difference is confined to the workshop in both counts. Both builds produce identical 512 × 512 packed shadow bytes and match at all 142 counter viewpoints. Those viewpoints test the market outside the workshop. They do not assess the new illustrations up close.

## Reproduce

Use Python, Pillow, Playwright, Google Chrome and Node from the repository root. The default servers are Leafpress on 5081 from `.local-check/leafpress-live` and Inkflight on 7200. Override these with `--old`, `--baseline` and `--new`. Run the timing pass alone on an idle machine.

```powershell
$out = '.local-check/inkflight-art/check'
python -B game/qa/inkflight_edges.py trials --out $out
python -B game/qa/inkflight_edges.py profile --out $out
python -B game/qa/inkflight_edges.py motion --out $out
python -B game/qa/inkflight_edges.py publication --out $out
```

The final step checks the evidence together. The `seal` step reruns those comparisons without opening the browser. Raw shadow textures stay in `.local-check/inkflight-art`. Publication pictures are checked on the same GPU as the original, with no trim override.
