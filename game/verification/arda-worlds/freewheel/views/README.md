# Freewheel · Frostwheel turns

In the [offline viewer](../index.html), choose the C2 side view at step 217 to compare headings. Step 215 shows how it happens. In Typebar C2 reaches the far side of the yellow disk in one 56 ms step. The segment runs 30.050 mm from the centre but neither end is within the 75 mm radius. Typebar turns C2 back towards the waypoint on the next update.

## Four passages

The [native traces](../traces/) replay the opposing-spawn destination from two sides of the market. Each runner travels separately. The simulation repeats 3, 71, 36, 100, 5, 43, 2 and 56 ms, starting with the 3 ms update. Zero-based step labels show completed movements.

| Runner and waypoint | Typebar segment | Start / closest / end in mm | Next waypoint chosen in Typebar | Next waypoint chosen in Freewheel |
|---|---|---|---:|---:|
| C2 at (−7.2, 8) | 150 → 151 | 94.789 / 0 / 110.171 | 158 · 6,262 ms | 152 · 6,004 ms |
| C2 at (5.2, 8) | 214 → 215 | 132.214 / 30.050 / 81.917 | 222 · 8,790 ms | 214 · 8,474 ms |
| C2 at (5.2, 13.2) | 246 → 247 | 114.597 / 0 / 90.363 | 254 · 10,054 ms | 240 · 9,480 ms |
| A2 at (5.2, 8) | 94 → 95 | 80.664 / 0 / 99.796 | 100 · 4,002 ms | 96 · 3,792 ms |

The target changes at the start of the indicated update. C2 and A2 now accept their first recorded crossing in this table on the following update. Both endpoints still fall outside the disk. C2 then reaches the two later corners on a different schedule. At steps 213 and 239 the endpoints themselves are inside, 48.355 mm and 26.232 mm from their respective centres. Those two changes follow from the earlier turn at the ledge.

C2 reaches the opposing spawn in 13,803 ms instead of 14,435 ms, saving 632 ms. A2 takes 11,004 ms instead of 11,275 ms, saving 271 ms. Both traces are grounded with zero wall contacts. The painted handrail post at (−7, 8.28) beside the first turn is a visual detail. Its minimum horizontal distance from C2’s sampled centre drops from 204.659 to 160.711 mm, or 149.925 mm at the nearest point of the new segment ending at 155. The post can line up with the boots in a photograph. This measurement alone cannot establish whether a limb intersects the post.

## Reading the evidence

For the earliest change look at the ledge at steps 151 and 152. A2’s return includes the corresponding response at 96.

Each plan uses the same scale as its neighbour. The smaller yellow disk on a distant view reflects the wider field needed to show both steps. A white dot marks the starting position. The solid dot marks the end and its arrow is the recorded facing direction. The bot can still travel along its former heading while turning. The number below each plan is the index of the selected route point. The middle readout uses the nearest point of the segment to the waypoint. The 75 mm disk is the steering tolerance. The physical player radius stays 450 mm. The closest approach is a geometric description of the recorded step. Passage alone does not guarantee that a new target is safe to select.

Play advances only through recorded positions. Its pacing uses six times each interval of the earlier track, with a minimum of 45 ms to make short steps visible. The timestamps show actual simulated time. The photographs stay at the labelled steps. Thirteen camera pairs use equal elapsed times. Two more, labelled **Քայլը հատումից հետո**, pair the first updates after reaching the market and north turn zones. This shows the steering responses at the same corner even if one runner is already further along by the same clock time.

The [receipt](comparison.json) includes camera coordinates, trace hashes, exact runner poses, timing and per-engine pixel differences. Photos use the in-game arena renderer at 640 × 360, clean of observer hands and HUD. Ground checks use the live walk surfaces and solid clearance. The Fitter carries slot 19. Each rendered position and angle comes directly from the server trace. Only limb phase and amplitude come from the client motion tracker, which observes every native update in this replay. Empty backgrounds must hash equally for each clock-matched pair within a renderer. The different-time comparisons can include moving snow. The visibility support includes equipment and shadows. A strong pixel changes by at least 32 in an RGB channel. Bounds start at the upper left and exclude the right and bottom edges.

## Reproduce

From the project root with Python, Pillow, Playwright, Chrome and both releases running, run the commands below. For an offline check of the committed files, use only the final three lines. Add `--screenshots` to the viewer check to save scratch previews.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/freewheel_views.py before --url http://127.0.0.1:5081
python -B game/qa/freewheel_views.py after --url http://127.0.0.1:7240
python -B game/qa/freewheel_views.py compare
python -B game/qa/freewheel_chart.py
python -B game/qa/freewheel_views.py verify
python -B game/qa/freewheel_chart.py --verify
python -B game/qa/freewheel_viewer.py
```

The [offline test](viewer.json) verifies all 30 pairs at 1200 × 900 and 320 × 568. Each viewport covers the 56 distinct lossless photographs, 484 paired map positions, the 75 mm radius, heading, labels, image links, paired 3× zoom, step toggles, keyboard input, playback and reset. The four duplicate images at C2 step 151 and A2 step 95 share the earlier files. The optional game link uses port 5081.
