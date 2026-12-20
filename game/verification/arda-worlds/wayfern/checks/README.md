# Wayfern regression checks

[Results](regression.json) bind the Fernspring and Wayfern publications to their server and Cloudbell map hashes. These checks follow existing walks, play routes and cameras. See also the [story runs](../stories/tours.json) and [Saffron combat measurements](../saffron/README.md).

## Finding the bend

The cabinet guide points to (8, 3). We ran the same [steering test](steering.json) before and after the paint, using the real Explore movement code at 30 and 60 Hz. The arch and hall centre were tested in both directions. One additional start was 19 cm east and 2 cm north of the arch centre.

| Fixed-yaw keyboard test | Blocked at 30 Hz | Blocked at 60 Hz |
| --- | ---: | ---: |
| Hall centre to east arch | 36 / 360 | 44 / 360 |
| East arch to centre | 0 / 360 | 0 / 360 |
| Offset east arch to centre | 4 / 360 | 16 / 360 |
| All three via the bend | 0 / 1,080 | 0 / 1,080 |

The fixed-yaw controller rounds its movement to eight directions. Turning to face the goal clears the direct route in every test. The keyboard obstruction and the successful bend are identical across builds. These checks establish where a route is passable. They do not measure how often a person will follow the paint.

## What stayed the same

* Both teams reached cover and crossed the ramps on all 24 maps. All 2,368 bot visits matched. The marks, side and opening summaries agreed for 3,072 distinct starting assignments.
* The [Cloudbell comparison](cloudbell.json) records 45,044 native samples. Both editions completed 128 door returns, 96 shelter returns and 41 patrol legs per side. No positions or sight results changed across 92,160 directional tests.
* Underfoot heights and material labels matched across 29,161 points at 5 cm spacing beside the east door, 15,953 additional grid points and 9,832 recorded actor positions.
* Both builds kept the 53 Free the vent actions per width, the Overflow walk, Twin gauges and Roof vent. Each renderer exported 18 postcards per build at Rain Chain Court and the fern nursery. Each PNG matched the captured game view and retained its expected caption. Animated water and reduced motion passed separately. Ambience and footsteps started off and the selected settings persisted.
* The atlas exercise checked 72 controls each at 320 and 1120 pixels wide, including travel and return. Of 24 cover views, only Cloudbell changed colour. Both painted maps retained their cameras. Four 90-second rooms per build produced 59 hits on bots in Fernspring and 65 in Wayfern. Three bots in each room used devices.

## What the paint changed

The strict alpha comparison **failed on 21 of 17,712 pairs**. All were local equipment checks. Masks for all contact and parked approaches matched exactly. In every view the actor remained visible or hidden as before, by both alpha and actual colour. The one smaller silhouette was the 640 × 360 west-north return, crouched on both sides at tick 58. It went from 7,725 to 7,724 pixels. Five masks gained one pixel each. The other 15 had different edge coverage at unchanged counts. The largest integrated alpha change was 64 on a 255-point scale.

The same checks detected 1,334 differences including background-dependent colour changes. With smoothing enabled the number of pixels showing the actor in natural colour changed by −8 to +16. Swapping both painted meshes back restored all 1,334 original observations. Restoring the current art reproduced all 1,334 new readings. Independent swaps reproduced both mask hashes on each of the 21 controls. The hall alone accounts for all 21 changes. The cabinet alone reproduced the original masks. Each of 17 unsmoothed comparisons changed one pixel. Each of four smoothed images changed four adjacent pixels. The only lost pixel was (310, 290), with alpha 64 before and zero after. Each changed point is recorded as x, y from the upper left, then alpha before and after.

The strict seal prints its own error and returns status 1 on this pair of builds. The runner requires a fresh receipt before continuing with the separate visibility and attribution checks. The [summary](regression.json) keeps `strictAlphaPassed` false and lists all changed masks, with both hashes in `cloudbell.masks.detail`.

## Timings

[Six inspection cameras](inspection.json) at 1× and 2× produced 288 readings per build at 800 × 450 on High. Median frame time moved from 5.1 to 5.1 ms and p95 from 8.8 to 8.6 ms.

[Match replay](replay.json) retained the same actor IDs throughout. All 16 image checkpoints matched for visible and uncovered silhouettes. Taking the median of three runs at each of 130 timestamps, p50 went from 0.9 to 0.95 ms and p95 from 1.91 to 1.91 ms. Static GPU pass p95 in the separate diagnostic went from 2.2 to 1.89 ms.

The replay used [Petal’s 16-seat recording](../../petal/cloudbell-conservatory.json.gz) and its [layout receipt](../../petal/performance.json). CPU wall time includes WebGL finish. The separate GPU pass measurements and load controls are in the replay receipt. Chrome ran on desktop Intel UHD Graphics 770 and simulated touch. Timing includes scheduling noise and excludes physical phone and display latency.

## Reproduce

Serve both published packages with isolated profiles. From the repository root run the following with the .NET 10 SDK, Python 3.10+, Playwright, Pillow, NumPy, Chrome and Node. Leave the GPU free for the final two checks.

```powershell
./game/qa/wayfern_regression.ps1 -Before .local-check/fernspring-release -After .local-check/wayfern-release -Old http://127.0.0.1:5081 -New http://127.0.0.1:6898
```

The [runner](../../../../qa/wayfern_regression.ps1) serializes the original commands, which ran in parallel where independent. It reuses the Fernspring postcard and steering tests. The [actor checks](../../../../qa/wayfern_regression_visibility.py) use Petal’s moving and held poses. Regenerate the five compact reports from the scratch results with the [validator](../../../../qa/wayfern_regression.py).

```powershell
python -B game/qa/wayfern_regression.py .local-check/wayfern-regression .local-check/wayfern-regression/verified
```
