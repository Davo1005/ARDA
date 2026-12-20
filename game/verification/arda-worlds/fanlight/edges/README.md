# Fanlight · what the frame hides

The open frame preserves every previously visible target in the tested views. It does obscure parts of actors. The largest proportional reduction on a confirmed recipient is the [uphill view at tick 28](after/hit-28-crop.png), where A3 falls from 19 to 15 pixels at 360×204 with smoothing off. A solid post would leave six.

## What C8 sees

C8 aims at moving A6. In the occupied room A3 receives the shot first at ticks 28 and 36–38. At tick 39 A6 takes priority. Removing only A3 gives A6 all five. At tick 28 the line to **A6** clears the lamp’s west edge by 63.8 mm. A3 lies within the same shot’s 450 mm target radius. A separate shot at the centre of parked A3 instead meets the lamp. The [direct duel photo](after/direct-28-crop.png) is a third case, with A3 running.

| Visible A3 pixels at tick 28 | Original | Four thin staves | Solid box | Open frame |
|---|---:|---:|---:|---:|
| WebGL 360×204, smoothing off | 19 | 16 | 6 | 15 |
| WebGL 360×204, smoothing on | 48 | 46 | 20 | 46 |
| WebGL 800×450 | 78 | 76 | 20 | 69 |
| Canvas 640×360 raster | 47 | — | — | 43 |

The trial adds four 14 mm square iron bars at the four combinations of ±210 mm in X and Z, 0.40–3.16 m high. The solid control replaces the lamp and marker with the full 44 cm square collision box. The actual frame includes collars, two rail bands and ornamental fans. Compared with the solid control it preserves more pixels in 114 of 360 WebGL samples and fewer in none. Compared with the original lamp, 132 masks change and 78 lose some pixels. Removing just the new frame reproduces all 360 original mask and colour readings exactly.

## The reverse shot

A6 can damage C8 at all five ticks. At 28 the [return view](after/downhill-28-crop.png) retains 18 of 19 WebGL pixels at 800×450. At 36–39 [A3 covers C8](after/overlap-36-crop.png) completely in both builds. [Remove only A3](after/clear-36-crop.png) with the frame still present and C8 returns with 72, 81, 82 and 82 pixels. The same check restores 38, 46, 50 and 47 pixels in Canvas. The remaining invisibility comes from the intervening teammate.

## Evidence and limits

- [Comparison](comparison.json) includes ten paired 800×450 WebGL scenes. Each `-crop.png` pairs the 48×48 view around the unoccluded target with its measured alpha, enlarged 5× with nearest-neighbour sampling. The right half is black when the target is completely hidden. Full frames use the original rendered view with held rival equipment and no player HUD.
- [Focused data](masks.json.gz) includes 120 cases on each of three WebGL settings plus 120 Canvas controls. WebGL tests equipped target alpha against the scene and peers without boot shadows, then checks colour contribution on that support. Canvas counts distinct raster coordinates with a nearer depth when the actor is drawn, folding extra central samples back to their pixel. Its RGB check includes natural shadows. Counts establish coverage, not player recognition.
- [Wider replay](wide-changes.json.gz) lists only the changed WebGL counts and hashes relative to [Wickglass](../../wickglass/motion/pairs.json.gz). All 11,178 baseline masks matched that archive. Of 5,259 visible samples, 1,556 masks change, 876 lose some pixels and none disappear. The largest relative change across all samples was a travel camera with a blocked centre shot at tick 26, from five pixels to three. Equipment checks around the aid chest and brake remain exact.
- Of 2,154 measurements with matching shot and intended or actual recipient, 2,130 are visible in both builds. The 24 hidden samples are the reverse overlap at four ticks, two assignments and three WebGL settings. Synthetic postures and travel headings have no attributed damage test. The focused and wider tests overlap and must not be added together.
- [Native checks](../routes/comparison.json) report 94,668 clear segments preserved, 461 additional marked contacts and 1,338 residual gaps. The frame marks the boundary without filling all collision space. Preserve its open centre and check the tick 28 silhouette again before thickening bars. The small viewport is a browser setting, not a test of a physical handset.

## Repeat

Serve Quillfire and Fanlight on separate local URLs. From the repository root use Chrome, Python, Pillow and Playwright.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/fanlight_edges.py before --url http://127.0.0.1:5081
python -B game/qa/fanlight_edges.py after --url http://127.0.0.1:7200
python -B game/qa/fanlight_edges.py seal
```

Append `--ledgers .local-check/fanlight-nav/sealed` to the last command to check both fresh room files against the archived [60 Hz contacts](../../wickglass/native/after-cerulean-contact.json). Both passed with only release and map revision changing. Rival animation uses 20 Hz observations, with additional native-position and travel-heading controls in the wider test. Identical camera and actor inputs share one draw. Both mark assignments remain separate in the results.
