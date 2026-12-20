# Icebound · Frostwheel floor edges

The [Armenian viewer](../index.html) compares the same post-step instant in two 60 Hz replays. Pick one of the three rooms or either team’s route to the opposing spawn. The photographs stay pinned to the first step of the old contact. Click a photograph for the unmarked 640 × 360 frame or use paired 3× magnification to see the boots and the floor.

## What blocked the runners

The [native traces](../traces/) cover 26 routes. In Breakwater the wall sweep accepted the intended X and Z at every one of the 1,959 clipped steps. The ground check then limited the movement toward positive Z, leaving the runner moving along the edge. The game counted one contact per episode, including long stretches of sliding. The nine cyan routes lost part of a single step each. The amber spawn route lost part of 110 steps and the 16 amber room routes each lost part of 115 steps.

| Photograph | Surface | Step from zero | Time after step | Z held back in Breakwater | Z held back in Icebound |
|---|---|---:|---:|---:|---:|
| C1 · studio | Stair foot | 347 | 5.800 s | 7.011 mm | 0 |
| C2 · opposing spawn | Stair foot | 369 | 6.167 s | 7.047 mm | 0 |
| A2 · opposing spawn | Landing | 272 | 4.550 s | 0.219 mm | 0 |
| A1 · parlour | Landing | 411 | 6.867 s | 0.259 mm | 0 |
| A1 · kitchen | Landing | 411 | 6.867 s | 0.259 mm | 0 |

In Icebound all 26 matching routes have zero contacts and zero clipped steps. The [measurements](comparison.json) preserve counts by route. The last two destinations share an approach, shown from opposite sides of the passage. Front edges can hide part of the player. The stair rail remains visible in the first two scenes.

## Reading the synchronized display

The circles show the 450 mm player radius. The tick selector advances the two positions together through 37 native steps, with the contact at the midpoint. Play runs at one-sixth speed. Tick zero shows the position after the first 1/60 second. The chart labels show the perpendicular distance from the player centre to the line Z = 8.20 m, extended beyond the edge with dashes. That projection alone cannot establish a collision. Surface 5 begins at X = −7 m, rising to the east. Surface 6 ends at X = 4 m and has a constant 1.60 m height. At A1 step 411 the new runner appears closer to this line. Its X is still 4.057 m, just east of the landing, compared with 3.901 m before. The smaller readouts use the rejected component in millimetres from the native movement record for that step. Differences below a pixel are best read from the numbers.

The ordinary arena renderer uses a fixed crouched observer, an isolated Fitter with slot 19 and the runner’s recorded feet, heading and movement status. The client samples every third step for limb motion. Positions are never blended. These views omit the observer’s weapon and HUD. Each paired capture requires an identical empty background inside its rendering mode. Pixel counts include any gear and shadow. Strong pixels change by 32 or more in one colour channel. Bounds start at the upper left and exclude the right and bottom endpoints.

## Reproduce

From the project root with Python, Pillow, Playwright, Chrome and both releases running, run the commands below. For an offline check of the committed files, use only the final three lines. Add `--screenshots` to the viewer check to save scratch previews.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/icebound_views.py before --url http://127.0.0.1:5081
python -B game/qa/icebound_views.py after --url http://127.0.0.1:7240
python -B game/qa/icebound_views.py compare
python -B game/qa/icebound_chart.py
python -B game/qa/icebound_views.py verify
python -B game/qa/icebound_chart.py --verify
python -B game/qa/icebound_viewer.py
```

The [offline viewer check](viewer.json) covers all twenty files at 1200 × 900 and 320 × 568, every step for each selection, keyboard navigation, playback, reset, paired magnification, photo links and horizontal fit.
