# Sailframe · Spindle Quay on Canvas

[Հայերեն դիտիչ](index.html) · [Camera comparisons](views/README.md) · [All 24 worlds](checks/README.md) · [Frame times](times.json) · [Matched passes](control.json)

Standing at the workshop door, a visitor looks across the wet yard towards the clock. In the software renderer a turn of the head used to rebuild two vectors for each of 4,192 surface orientations and recompute the same viewing ray many times. The [renderer](../../../work/full-game/PrismYard.Server/wwwroot/world-renderer.js) now reuses those vectors and keeps the inverse ray lengths at their original precision. It stores the main sample and both aiming samples separately. Resizing allocates a fresh table. Changing the focal length clears it, including scope and exploration zoom.

The paint pass writes directly to the existing clamped colour buffer. It skips the highlight calculation on surfaces with zero specular response and avoids raising zero to a power for surfaces facing away from the reflection. Meshes, textures, collision rules, camera limits, WebGL and sound settings are unchanged. The cache costs 1,972,800 extra bytes at a 640 × 360 internal resolution and 629,136 bytes at 360 × 204. Only the software path allocates it.

## What improved

The table shows median time inside the game’s render call in milliseconds. Chrome 159 ran one visible page at a time. Each row uses 72 samples per publication. The larger player renders its software geometry at 640 × 360. Both versions use the same internal resolutions.

| View | 800 × 450 before | After | 360 × 204 before | After |
|---|---:|---:|---:|---:|
| Threshold | 14.30 | 13.50 | 6.40 | 7.70 |
| Looking out | 19.00 | 18.10 | 8.50 | 8.05 |
| Stairs | 14.80 | 13.90 | 7.75 | 9.05 |
| Yard | 17.50 | 16.80 | 9.35 | 8.95 |
| All four sweeps | 17.15 | 16.50 | 8.50 | 8.40 |

At 800 × 450 each view took less time in both rounds. At 360 × 204 the threshold and stairs took longer in the full player, with an overall 95th percentile of 13.3 ms against 12.7 ms. At both sizes WebGL submission stayed at 0.6 ms. This only measures the time the browser takes to accept the work.

To separate the software cost from scheduling, the [control test](../../../qa/sailframe_control.py) drew each view three times at the same pose within one animation callback. Two independent modules loaded the earlier renderer. A third loaded the new one. The order covered all six permutations equally. All three used one scene, one set of materials and the same destination. At the end of every sweep their packed colours and depths matched.

* At 800 × 450 the new draw beat both copies in 135 of 144 comparisons. The median saving per matched frame was **1.05 ms** relative to the mean of the two older copies.
* At 360 × 204 the new draw beat both in 127 of 144 comparisons, saving **0.50 ms** by the same measure. This isolates the software drawing work. The end-to-end results for the smaller screen remain mixed.

## Long intervals

The [earlier recordings](../drydock/README.md#frame-timing) had occasional pauses over 200 ms. Neither version reproduced those pauses here. The longest animation interval during regular Canvas playback was 36.1 ms. Median intervals at 800 × 450 were 17.65 ms before and 17.60 ms after. At 360 × 204 both were 17.60 ms. The local evidence supports lower drawing cost. It does not establish a sustained frame rate gain or a fix for the original stalls.

The [timing harness](../../../qa/sailframe_times.py) records 3,264 samples in total. Ordinary playback alternates Freewheel, Sailframe, Sailframe, Freewheel. The second round reverses the order of cameras and resolutions. Each sweep warms up for ten frames before 36 observations. The instrumented runs use 20 observations and separate pages from ordinary playback. They cover only the threshold and the view out of the door.

| Diagnostic at 800 × 450 | Earlier threshold | New threshold | Earlier looking out | New looking out |
|---|---:|---:|---:|---:|
| Geometry, depth and material pass, ms | 15.95 | 15.70 | 24.20 | 22.90 |
| Same pass without material shading or colour writes, ms | 8.30 | 7.70 | 11.00 | 10.90 |

The reduced pass preserves projection, clipping, scan conversion, texture depth tests and the two extra aim samples. It is a diagnostic approximation. Subtracting these medians gives only a rough estimate of the material cost. Uploading the image and submitting the copy to the player took a median 0.1 ms on both builds. A separate forced one-pixel read took 2.7 ms on each. The callback gap includes waiting for the browser. Neither a submitted copy nor an animation timestamp measures physical display latency.

## Release checks

[All 28 photo pairs](views/comparison.json) match. The [67 moving frames](views/motion.json) also match for the final image, depth and both static buffers. The daytime clock view keeps rain within the doorway. Both teams remain visible. The renderer change refreshed 11 layout identifiers through the existing asset hashes. The other 13 historical identifiers stayed fixed. All 33 [recaptured atlas images](atlas.json) matched their earlier files.

[Gameplay checks](checks/regression.json) include 384 starts, 150 cover positions, 2,368 fixed visits with zero contacts, 384 pursuits, 3,072 races and 2,211,840 moving visibility decisions. Six existing pursuit contacts remain outside the quay. All 22 guides and 24 story exits passed. Ambience and footsteps start silent and saved choices persist.

The [clean launch](portable.json) used 1,319 tracked files. The [installed game](release.json) served the expected 1,145 assets on each port. Only the uncompressed renderer source and its generated compressed variants changed among the web files. The [live walk](live.json) reached the stitched sail and the quay by keyboard and touch, with checkpoint resume, reload and replay.

## Repeat

Run these from the repository root with Node 22+ and Python 3.10+. The first two commands exercise the current code. The remaining commands verify the saved measurements and gallery data offline.

```powershell
node game/qa/prismline_coverage.mjs
node game/qa/sailframe_rays.mjs
python -B game/qa/sailframe_times.py
python -B game/qa/sailframe_control.py
python -B game/qa/sailframe_gallery.py --verify
```

For new measurements use Chrome, Pillow and Playwright. Point the two URLs at Freewheel `bf389303` and Sailframe. The timing commands below write to scratch space. Run them separately, with other browser jobs stopped. The last command checks all 28 images in the offline viewer at page widths of 1,280 and 320 pixels.

```powershell
$old = 'http://127.0.0.1:5081'
$new = 'http://127.0.0.1:7240'
python -B game/qa/sailframe_times.py --before $old --after $new --folder .local-check/sailframe-repeat
python -B game/qa/sailframe_control.py --before $old --after $new --file .local-check/sailframe-repeat/control.json
python -B game/qa/sailframe_viewer.py
```

Launch the game with `python tools/run_local.py --port 5081` and open [Spindle Quay](http://127.0.0.1:5081/?world=cape-town). The next investigation follows [C4’s loft approach](../breakwater/traces/README.md) under a changed movement interval.
