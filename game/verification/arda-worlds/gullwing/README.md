# Gullwing · Six lights for Gull Hall

[Try the photo story](index.html) · [Compare the shutters](index.html#inspect) · [Visit all 24 worlds](index.html#routes) · [Run the checks](../../../../context/TECHNICAL.md#gullwing-checks)

In **Spindle Quay**, skip the trailer and choose **Explore world → Guide tug**. Get the [water crew past the patrol](../breakline/index.html) with **Radio → Four → Blue → Buoy → Two**. Select **[To hall](hall/entrance-320.jpg)** beside Again and Replay.

## Where the water goes

The AI put a red inspection seal on one shutter. The crew painted their two sails on the other. Choose [Eye](hall/eye-1120.jpg) to inspect the seal or [Jug](hall/jug-1120.jpg) to count the drops. Three turns open the inlet, feed the hall and fill the loft tanks. Undo steps back one pair. Replay returns to the unlit lamps. **Return to start** restores the original camera and zoom.

[Play the lights](index.html#reply) or compare [empty](lamps/webgl-empty-0.jpg), [two](lamps/webgl-1-880.jpg), [four](lamps/webgl-2-880.jpg) and [six](lamps/webgl-3-880.jpg) lit lamps. [Both renderers](lamps/lamps.json) show the finished state immediately with reduced motion. The signals run only during inspection. No sound was added. The [audio test](audio.json) checks silent first launch for ambience and footsteps, saved preferences, mute and page visibility.

[All 16 choices](hall/hall.json) passed at 1120 × 790 with a keyboard and 320 × 568 with touch emulation, including a return through a different world. The smallest measured scene height was 138 px. The [rescue](trail/breakline.json), [scanner](story/tidemark.json), [red thread](rosevault/waymark.json) and [24 starting stories](departures.json) keep their own choices. The [photo viewer](gallery.json) checks every image pair, lamp frame and destination in both widths.

## What changed at the corner

Compare with [Breakline](../breakline/README.md) at `75450c33`. The layouts, server shot results, collision boxes and old story choices match. [Geometry](geometry.json) limits the vertex adjustments to the pipe and clips, both leaves and their painted surface. A separate mesh adds 138 faces above 1.9 m. The [before and after photographs](art/gullwing.json) cover 176 views in each renderer with 64 additional crops.

| View | 640-wide focus pixels before → after | WebGL before → after | Canvas before → after |
| --- | ---: | ---: | ---: |
| [A5 at tick 97](art/crop-webgl-ab-c5a5-a5-aim-97.jpg) | 12 → 93 | 40 → 363 | 8 → 79 |
| [A8 at tick 218](art/crop-webgl-ab-c7a8-a8-aim-218.jpg) | 0 → 76 | 0 → 242 | 0 → 43 |
| [A7 at tick 345](art/crop-webgl-ab-c8a7-a7-aim-345.jpg) | 0 → 103 | 0 → 325 | 0 → 56 |

Each column uses its own sampling and resolution. Compare within a column. The [focus study](motion/gullwing-sight.json) includes 32 combinations of pipe, clips, two shutters and mural, with separate checks for carried items. Across 25,974 primary pairs, 36 hidden actors become visible with no pixel loss. All 14,772 foot lookups match. The 20 changes on the floor grid fall inside wall clearance. A5 at 98 improves from 16 to 112 in the 640-wide test. A sliver can appear while the centre is still behind cover. No sampled rival lost pixels across the 280 aimed image comparisons. The narrowest measured horizontal gap at tick 97 is about **0.74 mm**. Repeat the complete sweep after any further work on that wall.

The [native checks](native/gullwing-navigation.json) find 128 false obstructions across 13 seat pairs per movement policy in the previous scene. The new scene matches 59,676 open and 50,881 stopped torso segments per policy. Both retain the 2,455 existing receiver corrections. The two team assignments, 92,160 moving sight samples, 960 story approach checks and eight local bot rooms cover separate parts of the test. Bot impact totals vary between live runs. The paired [route checks](routes.json), [opening races](races.json), [camera paths](paths.json) and [24-world bot checks](nav.json) keep the original routes. Across ten race reports the 3,456 results match.

## Rendering cost and limits

The [High replay](art-replay.json) used the same [input tape](cape-town.json.gz) on both builds. The median stayed at 1.0 ms and p95 moved from 2.24 to 2.14 ms. In the [repeat run](art-late.json) the median stayed at 0.9 ms and p95 moved from 2.04 to 1.84 ms. [Batching across three quality levels](performance.json) · [Lighting](lighting.json) · [Static views](views.json). Actor identities, depth and uncovered masks match on the replay. This sample only grazes the hall, so the focused views above are needed to measure the visibility change.

The inspection tests use 800 × 450 High with WebGL finish and readback. The table puts the earlier build first in both run orders.

| Area | Median in ms | p95 in ms |
| --- | ---: | ---: |
| [Hall](hall-cost.json) | 4.6 → 4.6 | 13.0 → 12.9 |
| [Hall, reverse order](reverse-hall-cost.json) | 3.3 → 3.3 | 7.1 → 6.6 |
| [Receiver](inspection.json) | 3.9 → 3.9 | 10.6 → 9.6 |
| [Receiver, reverse order](reverse-inspection.json) | 3.4 → 3.5 | 9.3 → 9.1 |

These are shared desktop samples. The small receiver median increase in the reverse run warrants a repeat on the target device. Physical handset performance and touch were not tested. The other 23 worlds retain their previous artwork in this release.
