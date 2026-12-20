# Typebar · Ink Junction

The [Armenian viewer](../index.html) compares the same six camera positions and post-step times in Drydock and Typebar. Click a photo for the clean 640 × 360 frame, or choose 3× to see both runners’ feet at the same scale. The slider moves both tracks together while the photographs stay at their labelled steps.

## The east edge

In Drydock A5 runs south at 6 m/s along X = 6 m. The press occupies X 2.45 to 5.55 m and Z 14.40 to 15.60 m. Movement expands these bounds by 450 mm in each direction. At step 65 the centre reaches Z = 16 m, just inside that Z interval and precisely on the expanded X edge. The room counts a single contact. The desired endpoint and the actual endpoint still agree. The centre stays on that boundary through step 85.

Typebar steers A5 away from that edge. The smallest sampled clearance at 60 Hz becomes 6.818 mm. Across the 16 starts the single contact disappears and all arrival ticks stay the same. A5 finishes at tick 365, or 6.100 seconds, in both runs.

| Camera | Tick from zero | Time in seconds | Drydock gap in mm | Typebar gap in mm | Strong changes, WebGL / Canvas |
|---|---:|---:|---:|---:|---:|
| A5 front | 65 | 1.100 | 0 | 6.818 | 1,065 / 1,000 |
| A5 back | 65 | 1.100 | 0 | 6.818 | 629 / 508 |
| A5 alongside | 76 | 1.283 | 0 | 8.068 | 899 / 941 |
| A5 turning | 112 | 1.883 | 761.813 | 762.257 | 1,025 / 993 |
| A3 west edge | 117 | 1.967 | 8.277 | 8.277 | 0 / 0 |
| C5 opposite ramp | 380 | 6.350 | — | — | 0 / 0 |

Pixel changes include the resulting gait and heading. The press gap comes from the recorded feet and collision footprint. A boot's silhouette alone cannot establish clearance. Both control views match pixel for pixel in each renderer. The four duplicate files share the corresponding Drydock photographs.

## Read the plan

Each square shows the 900 mm span used in the horizontal wall test, centred on the native position. The dashed frame around the press marks the limit for a player centre. The gauge enlarges the larger of the two signed axis gaps, in millimetres. Its scale adapts to the range shown at each step. At a corner this reports the game's box clearance along the more separated axis. On the C5 deck approach the display instead measures the straight-line distance in the horizontal plane to the goal at (4, 2). The chart preserves every step in the displayed window. Playback advances one per 75 ms. Times include the first step at tick zero and are rounded to the nearest millisecond.

The [measurements](comparison.json) include hashes for the two [recorded runs](../traces/) and preserve the full-resolution poses. Each photograph uses the ordinary arena renderer with a grounded, crouched spectator. The replay isolates one Fitter carrying slot 19, omitting the spectator's weapon and HUD. The runner keeps the exact 60 Hz location and yaw. The client uses every third sample to animate the limbs. Each before/after pair must match exactly with the runner removed in its rendering mode. The visible pixel counts include the actor, equipment and any shadow. Strong pixels change by at least 32 in one RGB channel. Bounds start at the upper left and exclude the right and bottom edges.

## Reproduce

From the project root with Python, Pillow, Playwright, Chrome and both releases running, run the commands below. For an offline check of the committed files, use only the final three lines. Add `--screenshots` to the viewer check to save scratch previews.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/typebar_views.py before --url http://127.0.0.1:5081
python -B game/qa/typebar_views.py after --url http://127.0.0.1:7240
python -B game/qa/typebar_views.py compare
python -B game/qa/typebar_chart.py
python -B game/qa/typebar_views.py verify
python -B game/qa/typebar_chart.py --verify
python -B game/qa/typebar_viewer.py
```


The [offline check](viewer.json) covers all 12 pairs and 20 distinct files at 1200 × 900 and 320 × 568. Each viewport checks 790 paired plan positions, the changing scale, keyboard movement, paired zoom, playback, reset, horizontal fit and the image links. The optional link to the game needs a local player on port 5081.
