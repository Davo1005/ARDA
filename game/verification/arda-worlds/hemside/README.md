# Hemside · Coil Market

19 December 2026 · [Compare the two faces](index.html) · [Follow the westward step](step.html) · [Repeat the checks](../../../../context/TECHNICAL.md#hemside-checks)

The umbrella makers sheltered a sealed letter beneath six folds of paper. On the other side of the locker, a machine has removed a gold fold and filed it below the letter.

Open [Coil Market](http://127.0.0.1:5081/?world=tokyo). Choose **Skip trailer → Explore world → Visit front line → Visit crossing → Cover view → Paper crane → Pinwheel → Paper umbrella → 2×**. Choose **Rib scan → 2×** to find the missing fold. Continue to the kite or choose **Back to route → Other side → Cover view** to take the circuit in reverse.

| Stop | WebGL | Canvas | Oblique view | Touch layout |
|---|---|---|---|---|
| Paper umbrella | [Red folds](webgl-umbrella-2.jpg) | [Sealed letter](canvas-umbrella-2.jpg) | [Pleats](webgl-pleats-2.jpg) | [Hook](visit-umbrella-320.jpg) |
| Rib scan | [Blue line](webgl-ribs-2.jpg) | [Lower drawer](canvas-ribs-2.jpg) | [Pincer](webgl-grip-2.jpg) | [Gold fold](visit-ribs-320.jpg) |

The [middle locker](hemside.json) stands at (−1.375, −3.5). The folds, letter and pincer add 306 triangles inside the existing steel trim. The service handles and dimensions remain unchanged. We compared Twinfare (commit `9d322f63`, map `1d16bafe`) with Hemside (map `1b7c6254`). Only `tokyo` changed revision across [24 crossings](crossings.json).

## Why does the target appear for one tick?

At the separate return locker, both players crouch. A8 walks west while tracking C8 at a +380 mm offset. Four pixels show real target colour on the smoothed small display at tick 14. Their largest channel difference is only 7 out of 255. The [viewer](step.html) outlines them on the original crops. The outline is optional. Select either image to see the unmarked photograph.

| Display | Body colour pixels at ticks 13 / 14 / 15 | Continuous colour through tick 39 |
|---|---|---|
| 360 × 204, smoothing off | 0 / 0 / 0 | From tick 16 |
| 360 × 204, smoothing on | 0 / 4 / 0 | From tick 16 |
| 800 × 450, smoothing off | 2 / 2 / 2 | From tick 9 |

[All 51 photo pairs](coil-edge-photos.json) and [the measured runs](coil-edge.json) use the game camera. To count a pixel, the target must both pass the body depth check and change the final colour at that pixel. Removing the target preserves all boot shadows. A duel and the occupied room agree on these intervals.

The [profile tests](coil-edge-profile.json) closed the shell, rubber base, cap and six trims separately. The signal remained. A larger box filling the recessed edges hid it. Removing the rubber foot produced 4 / 8 / 4 pixels. Removing the low west guard alone produced 0 / 4 / 4. Holding the camera at tick 13 and advancing only the actors and clock kept the glimpse absent. The same field of view at 720 × 408 produced 2 / 2 / 2 pixels. At 1440 × 816 it produced 5 / 6 / 8. The small display samples a sliver of the actual silhouette around the edge.

At +432 mm the target drops out on tick 13 and at +430 mm on tick 14. Both small-screen settings reproduce these two gaps. The [wider raster trials](width-test.json) tested nine internal widths at the same 360 × 204 output. At 450 columns, the three early glimpses became continuous over ticks 11–15, but five previously hidden duel starts gained colour. Of 512 westward duel samples, 39 lost colour and 121 gained it. At 900 columns 23 hidden starts gained colour. We kept the original sampling, geometry and user settings. [Replay the width test](widths.py) to compare the [recorded counts](trial-widths.json). Each value pair lists the original and trial counts.

## When does cover stop a shot?

The [46-tick trial](after-comparison.json) records a hit on C8 through tick 35 across nine combinations of models and rosters. At tick 36, the middle locker blocks the shot at 27.185 m. Target cylinder entry would be at 47.786 m. The body stays partly visible through tick 39. Each shot starts in an independent room.

- [Native checks](native/README.md) covered 9,420 regular commands, 1,152 on the extended eastern path and 414 on the extended western path. Removing the 432 overlapping commands leaves 10,554 distinct cases. Positions, camera headings, hits, damage and interpolated actors matched [Twinfare](before-comparison.json) and the earlier Foldline reference.
- [6,240 short observations](coil-edge-frames.json) and 276 extended observations matched between builds. The [five display controls](corner.json) retained the 31 signed starts. The +410 mm smoothed duel retained four body samples and two changed colour pixels.
- The [two teams’ routes](routes.json), [four stance circuits and two 13-turn patrols](coil-return.json), [16 motion and 16 shelter traces](cover-approaches.json) and [92,160 moving sight samples](sight.json) passed. All [four bot rooms](encounters.json) recorded device use and opposing impacts. Across all 24 maps, 3,456 opening comparisons and [196,788 frames in 286 earlier walks](paths.json) matched.
- The [tour](panels.json) covered 44 visits, 12 postcards, 12 scenic returns and four returns to the saved crossing. The [kite banks](foldline.json) and [previous equipment](equipment/coil.json) retained their actor masks. [Sound](audio.json) starts with ambience and footsteps muted and retains each user's choices.

## Rendering cost

The [fixed views](views.json) retained 761 draw submissions. Submitted vertices rose from 2,233,665 to 2,244,201. Each 800 × 450 High inspection timed 192 moving frames per build with one-pixel readback. The [16-seat replay](performance.json) separately compared multi-draw on and off in Hemside. Both paths produced identical fixed-view pixels. Phone layouts and touch input were emulated on desktop. Physical handset performance remains unverified.

| Inspection | Median, Twinfare → Hemside | p95, Twinfare → Hemside |
|---|---|---|
| [First pass](inspection-times.json) | 16.1 → 15.8 ms | 17.9 → 18.3 ms |
| [Repeat](inspection-quiet.json) | 15.55 → 15.55 ms | 17.8 → 17.7 ms |

With multi-draw enabled, the two 16-seat High replay medians were 1.70 and 1.15 ms. The first run shared this machine with other verification work. The replay uses a different workload from the inspection passes.
