# Tideprint · Saffron Tideworks

[Open the offline viewer](index.html) to compare the locker, both ramps and the conveyor. Pick a player and a tick under [Sight](index.html#sight) to see the exact view. [Story](index.html#story) follows the choices using screenshots from the game. [24 maps](index.html#worlds) shows the first clear shot for every starting pair.

In Explore, choose **Free the case**. The AI has stopped a clinic delivery. The medics painted two white stripes above the green glass and on one of three cases. Try **Locker → Badge → Two → Middle → Vane → Unlatch**. A wrong count leads to the AI scanner. A wrong case leads to the blocked line. Both routes let you try again. The existing [missing vane](panels/missing-vane.json), [open latch](panels/open-latch.json) and [Salt walk](walk/walk.json) still work separately.

## What changed at the crossing

Only Saffron Tideworks changed revision from [Register](../register/README.md) at `fa289fd4`. The new mesh has 277 decorative faces. No new collision or walking surfaces were added. The [70 photo pairs](art/tideprint.json) include 11 site views and 24 moving views in each renderer. The marks on the incline give Amber 4 a clue before the crest. From some angles the centre disc hides the flat deck stripes, leaving the red and gold sides visible.

| Route at 60 ticks per second | Last blocked tick | Clear ticks | Next obstacle |
|---|---:|---|---|
| Cyan 2 → B, Amber 4 → A | 82 | 83–111 | Locker |
| Same run | 119 | 120–142 | North ramp |
| Same run | 447 | 448–624 | Trial ends |
| Cyan 2 → A, Amber 4 → B | 444 | 445–533 | Trial ends |
| Cyan 7 → A, Amber 3 → B | 163 | 164 | North ramp |

The [native comparison](comparison.json) matches 30,438 poses on 32 paths, against both moving and stopped arrivals. In 128 races Cyan reached the deck first 60 times and Amber 68 times. Every first sight preceded the first arrival. The reverse C2/A4 crossing clears the edge by 1.16 mm at tick 445. There are 100 assignments with more than one clear interval and eight single-tick intervals. Two of those intervals are first openings. Holding the first arrival changes later windows in five assignments in both builds.

- [Both teams](after-saffron-returns.json) repeated 128 doorway returns and 41 patrol legs per side. [Moving sight](sight.json) matched in 92,160 samples. [Four local rooms](saffron-rooms.json) recorded 2,331 states. All twelve bots used devices and each travelled at least 50.25 m.
- Earlier deck paint changed 59 actor silhouettes. Fitting the paint to the centre tread plates restored every outline. [34,248 final comparisons](motion/tideprint-sight.json) include 3,634 offscreen samples. Hiding the new mesh reversed all 975 colour differences. No rival disappeared. Ground height and material matched in 18,260 checks.
- The [touch and keyboard runs](story/tideprint.json) cover every choice, retries, reduced motion, manual zoom and return. On a 320 × 568 viewport, the smallest scene was 138 px tall. The [30 story checks](story-checks.json) cover 14 maps and 916 visits. Two scripts cover Breakwater. The earlier stories ran on a parallel build with the same web files except the Saffron stencil.
- [Routes](routes.json) and [first arrivals](first-arrivals.json) cover 24 maps with 3,072 distinct starting assignments across 3,456 comparisons. [286 paths](paths.json) matched across 196,788 frames. [20 walks](walks.json) retain 68 stops and 8,338 camera frames. [Desktop](tour-1120.json) and [portrait](tour-320.json) tours each checked 72 detour returns. [Audio](audio.json) retained silent defaults for ambience and footsteps, saved settings, mute and waiting-room behaviour.

## Local rendering results

The five [fixed views](views.json) still use 341 draw calls in total. Ranges rose from 597 to 612 and submitted vertices from 648,576 to 669,060. Each pass below measures 288 frames per build across six views at two zoom settings, through WebGL finish and one-pixel readback at 800 × 450. Other work on the desktop can affect these measurements. The last pass loads Tideprint first.

| Pass | Register median / p95 in ms | Tideprint median / p95 in ms |
|---|---|---|
| [First](inspection-first.json) | 3.5 / 6.0 | 3.6 / 5.8 |
| [Repeat](inspection-quiet.json) | 5.2 / 8.2 | 5.3 / 8.0 |
| [Reversed](inspection-reverse.json) | 5.1 / 8.2 | 5.1 / 8.4 |

The [16-seat replay](performance.json) compares single and multi-draw on Tideprint using a [143-frame capture](../brinefall/saffron-tideworks.json.gz). Each detail level includes 16 sampled frames, seven with visible actor pixels and nine with occluded pixels. The fixed-view audit matched cameras, pixels and frustum candidate counts. Physical phones and internet play remain untested.

[Reproduce these checks](../../../../context/TECHNICAL.md#tideprint-checks) · [Next measurements at Reedline Conservatory](reedline-seed.json)
