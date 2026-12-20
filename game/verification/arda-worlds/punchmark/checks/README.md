# Punchmark checks

The [paired measurements](regression.json) compare Quillbend with Punchmark. All 24 worlds acquired new revision IDs when the shared renderers changed. The report links each revision to a served map and records SHA-256 digests for both server binaries, both renderers, the shared arena layout, the map and walk sources, and the manifest of 144 atlas photographs.

## Ink Junction

- The 3,576 WebGL actor masks at 480 × 270 have two references in [Quillbend's report](../../quillbend/checks/regression.json). Its `masks.before` is a digest of the full Imprint sample set before paint, and `masks.after` records the original painted version. Both include the camera, target configuration, full silhouette and depth-tested alpha hash. The repeated Quillbend capture matched its fingerprint. Punchmark matched Imprint, restoring 144 turn and 477 step masks. The other groups were unchanged, including the 1,464 C5/A7 moving samples. The ground and material probes matched in all 125 positions.
- The two sides of the tram have 672 additional samples from 28 paired positions, with 432 visible and 240 fully blocked. These test both directions and both shooter and target heights at three detail levels. All visible and full silhouette hashes matched.
- In Canvas, each build renders 336 turn and step views with and without paint at 480 × 270. The unpainted pass removes only the two floor quills and leaves the rail art in place. It compares the rival's depth against the stationary scene on every ray, including the extra horizontal focus samples. Both unpainted references match. Of 2,224,450 actor samples in these views, Quillbend hid 2,209 in 204 views. Punchmark hid none. The floor paint still changed colour on 709,710 static samples without writing any depth. These counts include repeated positions and the two extra focus rays.
- Native checks cover 17,468 route samples and 92,160 moving sight comparisons. Stationary room damage and recipients matched over 115,976 shots. C5 and A7 scored 236 intended hits and eight misses in each of the duel and occupied trials. The 25 targeted views also preserved their recorded counts at 360 × 204 with smoothing enabled.

## Other checks

- Coalclay’s 92,160 moving ray comparisons had zero sight or position changes. Both teams and all 384 starts, 150 cover locations, 2,368 visits and 3,072 opening races matched. The 31 live bot rooms per build have mode-specific activity checks. The report preserves live outcomes separately, since timing can vary.
- 22 guided walks retained their source modules and 9,002 camera frames at 76 stops. The path comparisons matched 196,788 frames on 286 directed paths. All 24 stories returned to their starting view. Background sound and footsteps start off. Saved choices, independent step playback, page hiding and mute behaviour passed in both builds.
- The shared tests compare 720 WebGL actor masks and full silhouettes, 144 station images, and 48 colour captures in each of WebGL and Canvas. The static renderer comparison uses the same candidate geometry in both renderers across 480 frames. It includes the WebGL path without multi-draw. Results apply to these desktop Chrome samples.

## Repeat

From the repository root with .NET, Node, Python with Playwright and Chrome installed, serve the two builds separately. Default package roots are `.local-check/quillbend-rail` and `.local-check/punchmark-print`, on ports 5081 and 7026.

```powershell
./game/qa/punchmark_checks.ps1
```

Use `-Before`, `-After`, `-Old` and `-New` to override package paths and server origins. The default report is `.local-check/punchmark-checks/verified/regression.json`. Reproduction of the archived Imprint digest uses the earlier [Quillbend suite](../../quillbend/checks/README.md). Exact mask hashes may vary with the renderer and device.
