# Spoke · Frostwheel return through the market

The [Armenian viewer](../index.html) opens on the stairs at step 165. A2 in Spoke is already facing the route out. Select step 160 to see the first change in heading, then step 284 to see the lead at the opposite spawn. The photographs stay on the selected step while the diagrams play through the surrounding movement.

## Following A2

The [Caprail trace](../traces/before-99.json.gz) and [Spoke trace](../traces/after-99.json.gz) repeat 3, 71, 36, 99, 5, 43, 2 and 54 ms from the start. A2 and C2 run independently toward the opposing spawn. Both stay grounded with zero wall contacts. Step numbers start at zero. Photograph times include the entire labelled step. The bot selects a new target at the **start** of a step.

| Event | Caprail | Spoke |
|---|---:|---:|
| Select the market crossing, start of step 96 | 3,756 ms | 3,756 ms |
| Distance to the exit at the end of step 159 | 246.753 mm | 246.753 mm |
| Facing at the end of step 160 | 1.571 rad | 0.338 rad |
| Speed at the end of step 161 | 0.304 m/s | 1.395 m/s |
| First step ending inside the exit disk | 169 · 39.659 mm | 163 · 59.973 mm |
| Select point 136, start of the exit step | 170 · 6,647 ms | 164 · 6,469 ms |
| Distance to the spawn at 11,169 ms, end of step 284 | 422.187 mm | 0.496 mm |
| A2 completes the route | 288 · 11,271 ms | 284 · 11,169 ms |
| C2 completes the control run | 348 · 13,673 ms | 348 · 13,673 ms |

A2 selects the exit 178 ms earlier and finishes 102 ms earlier. The first step ending inside the spawn disk is 287 in Caprail and 283 in Spoke. The trace includes the following update in the completion time. Nineteen camera pairs per renderer compare equal elapsed times. Two pairs line up the decisions at different times. The exit photographs show step ends at 6,683 and 6,474 ms, and the two finish photographs show the end of each run.

## Reading the diagrams and photographs

The paired diagrams share a scale. The steering disk has a 75 mm radius and the physical player radius remains 450 mm. The hollow marker starts a step and the solid marker ends it. Its arrow shows facing while the bar shows speed. The middle distance measures the closest point along the straight segment joining the recorded endpoints. This geometric estimate does not reconstruct the intermediate physics. Playback follows the recorded samples at six times the Caprail step duration with a 45 ms minimum display time.

The [measurement record](comparison.json) lists server and map revisions, trace hashes, observer positions, actor poses and per-renderer differences. Each publication renders the trace in Chrome at 640 × 360 with its own arena client. The Fitter carries slot 19. The client calculates gait from the complete sequence of recorded movements. Each camera passes live floor and solid clearance checks. Observer hands and HUD are hidden.

Empty backgrounds match exactly within a renderer for all equal-time shots. Different-time pairs may include changes in snow. A strong pixel differs by at least 32 in one RGB channel. At step 160 there are 8,117 strong changes in WebGL and 8,225 in Canvas. The six earlier A2 pairs and two C2 pairs remain pixel-identical in both renderers. The 84 photographs share 66 distinct lossless files, including one shared Spoke arrival per renderer across the two finish comparisons.

## Reproduce

From the project root use Python 3.10 or later, Pillow, Playwright and Chrome. The first capture requires Caprail on 5081 and the second requires Spoke on 7240. For offline verification of the checked-in files run only the final three Python commands. Add `--screenshots` to the viewer check to save local previews.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/spoke_views.py before --url http://127.0.0.1:5081
python -B game/qa/spoke_views.py after --url http://127.0.0.1:7240
python -B game/qa/spoke_views.py compare
python -B game/qa/spoke_chart.py
python -B game/qa/spoke_views.py verify
python -B game/qa/spoke_chart.py --verify
python -B game/qa/spoke_viewer.py
```

The [offline viewer checks](viewer.json) cover all 42 pairs and 840 paired diagram samples per viewport at 1200 × 900 and 320 × 568. They exercise the image links, synchronized 3× zoom, labels, heading, movement, distances, keyboard controls, playback and reset. The optional game link points to port 5081.
