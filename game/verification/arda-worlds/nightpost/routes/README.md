# Nightpost · The two gate approaches

[Paired measures](comparison.json) · [Recorded routes](routes.json.gz) · [Driver](../../../../qa/nightpost_routes.py)

The repair wall gained 335 triangles. The tested scene grew from 125,219 to 125,554 triangles. Positions and material assignments outside that mesh matched [Quilltip](../../quilltip/routes/README.md). The two gate posts still leave a 2,040 mm opening.

| Control | Result on each build |
|---|---|
| Passage, both directions | 13,692 crossings and 24 stops at the outer offsets |
| Walking, turns and patrols | 1,312 bot legs matched |
| Moving room | 11,564 hits, 78,320 blocked lines and 804 outside the target |
| Occupied room | 200 intended hits and 32 blocked shots |
| Previously clear directions | 430 with a visible body on both renderers |

## Can a player still see the rival?

Each run uses 232 aimed views, 72 fixed cameras and 252 poses on the moving route. The latter place the rival at nine gate positions at both heights for each of 14 visits to the letter. These include standing and crouched passes in both directions. Repeat with and without the held item, for each of four renderer settings. Five of the 32 blocked lines show part of a rival. The cover still stops each shot.

All 4,448 body footprints and every visibility decision match. The paint behind the target changes the number of pixels that differ when the target is drawn. The following table counts those cases. A change in contrast strength alone does not count here.

| Mode | Equipped | Item hidden | Range in pixels |
|---|---:|---:|---:|
| WebGL 800 × 450 | 0 | 0 | 0 |
| WebGL 360 × 204 | 0 | 0 | 0 |
| WebGL 360 × 204, smoothing | 237 | 239 | −9 to +13 |
| Canvas 640 × 360 | 1 | 1 | +1 |

The [photographs](../index.html) show the conditions behind the masks. At return step 83, the smallest body contrast count on unsmoothed 360-wide WebGL was 2,888 in both equipment states. The results describe desktop Chrome. A physical phone check remains open.

## Reproduce

Use the .NET SDK, Node, Python, Pillow, Playwright and Chrome. Publish the two builds under the checkout. Supply the actual private URL and matching publication for each stage. The verifier reads the archived files and checks the before stage against Quilltip.

```powershell
python -B game/qa/nightpost_routes.py before --publication .local-check/quilltip-live --url http://127.0.0.1:5081
python -B game/qa/nightpost_routes.py after --publication .local-check/nightpost-live --url http://127.0.0.1:7261
python -B game/qa/nightpost_routes.py seal
python -B game/qa/nightpost_routes.py verify
```
