# Breakwater · East loft replay

Open the [Armenian viewer](../index.html) locally. Each selector keeps two 640 × 360 lossless frames side by side or stacked on a phone. The map shows the centre and the movement footprint on the horizontal plane. The solid line and diamond represent Breakwater. The dashed line and open circle represent Bluewake.

The two runners are separate, unoccupied approaches to the eastern sailmakers’ loft. In the [native replays](../traces/) each uses the same phase of the repeating 3, 71, 36, 100, 5, 43, 2, 56 ms schedule. The photographs match the exact step on which Bluewake's contact counter increased. At the divider this was a 36 ms step. At the outer wall it was a 100 ms step.

| Seat and camera | Wall | Step | Time after step | Bluewake gap | Breakwater gap at that instant | Closest Breakwater pass |
|---|---:|---:|---:|---:|---:|---:|
| C4 · rail | 26 | 602 | 23,810 ms | 0 mm | 19.162 mm | 19.162 mm |
| C4 · wall | 22 | 627 | 24,858 ms | 0 mm | 30.577 mm | 30.577 mm |
| A2 · rail | 26 | 306 | 12,118 ms | 0 mm | 18.986 mm | 18.986 mm |
| A2 · wall | 22 | 331 | 13,166 ms | 0 mm | 30.576 mm | 30.576 mm |

The clock starts at zero. The elapsed time is the recorded pre-step time plus the duration of the current step. All clearance values are horizontal gaps to the chosen collision box, using its 450 mm player allowance on both axes and the larger signed axis gap. Whole-run minima use all recorded post-step positions. These values do not describe clothing or equipment.

**Reading the map.** The square around each centre is 900 mm wide. The stair divider is 26, the outer wall 22 and the treads are between them. Each slider position advances one movement step. Elapsed time is shown in milliseconds because the steps have unequal duration. Moving the slider leaves the photographs at the original contact. The reset button returns to their instant. The 3× button crops both existing photographs to the same region around the feet. Click either picture to open the entire frame.

**Reading the images.** Each photograph uses the normal arena renderer with a stationary crouched observer on a walkable surface at height 3.2 m. The runner uses the real feet, heading, movement flag, Fitter rig and slot 19 from the replay. The game's motion tracker receives the irregular samples at their recorded times, supplying only limb phase and amplitude for the illustration. No interpolation changes the runner's position or yaw. The observer has no visible first-person weapon or HUD. The rail naturally covers part of the figure when looking across to wall 22. From A2’s observer on the threshold, streaks of rain are visible over the interior in both versions.

[Measurements](comparison.json) include the empty-room RGBA digest, encoded WebP hash and difference bounds. Each empty-room reference matched within its renderer. `pixels` counts differences from that reference, including clothing, gear and any shadow. `strong` counts changes of at least 32 in a colour channel. The separate `difference` compares occupied frames across builds. Bounds use top-left pixels with right and bottom excluded. The smallest change is 469 strong pixels in the A2 rail pair using WebGL.

## Reproduce

From the project root with Python, Pillow, Playwright, Chrome and both releases running, run the commands below. For an offline check of the committed files, use only the final three lines. Add `--screenshots` to the viewer check to save scratch previews.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/breakwater_views.py before --url http://127.0.0.1:5081
python -B game/qa/breakwater_views.py after --url http://127.0.0.1:7240
python -B game/qa/breakwater_views.py compare
python -B game/qa/breakwater_chart.py
python -B game/qa/breakwater_views.py verify
python -B game/qa/breakwater_chart.py --verify
python -B game/qa/breakwater_viewer.py
```

The [offline viewer check](viewer.json) covers all sixteen files at 1200 × 900 and 320 × 568, every step for each selection, keyboard navigation, reset, paired magnification, photo links and horizontal fit.
