# Dewmark · Rain Gardens

[Open the comparison](index.html) locally in a browser. In the game, choose **Explore world → Find tray nine**. The lens shows eight trays. A hummingbird leads past the scanner to the growers’ cloth chart. Read the three bars on the seal to find the ninth tray and the pink flowers it grew. Try **Top**, **Eye** and **Two** to retrace the clues. Take **Lens → Wall → Low → Look → Bird → Seal → Three → Pink** to finish.

[The bird](art/webgl-hummingbird.jpg) · [The chart](art/webgl-partition.jpg) · [The stepping stones](art/webgl-path.jpg) · [The flower bed on a narrow screen](story/bed-320.jpg)

## What changed

The reference is Waypost at `df0eb897`. Dewmark’s Rain Gardens revision is `f35c9b7e5d48456a24f8c10eb99cbcfdf35fcd6f0d938b65f46f49551f46b4a2`. The new mesh has 389 decorative faces, including 70 triangles for the five stones. The [art comparison](art/dewmark.json) pairs 13 views and 54 timed views on each of WebGL and Canvas. It checks the marks at full size before saving reduced pictures.

Originally, cutting new triangles into a flat stone shifted depth under a moving foot. The painted version keeps the same triangle fans. The ground retains the old polygon list for height and material queries. Compare the boot [before](motion/photos/before-stones-north-east-SS-out-42.png) and [after](motion/photos/after-stones-north-east-SS-out-42.png). We checked 12,424 player and camera positions and 10,537 grid points through the stones. No height or floor material changed.

Eleven other maps include the shared renderer in their revision. They acquired new versions too. For all 23 other maps, both [crossing directions](crossings.json) and the [cover camera](retained/cover.json) produced byte-identical JPEGs. The [static test](static.json) reads the original Rain Gardens floor geometry from Waypost before testing the new floor index. [Lighting](lighting.json) and [fallback views](fallback.json) cover all 24 maps.

## Sight and movement

[Compare the cameras](index.html#sight) with the [native simulation](comparison.json). All 128 first openings precede the first arrival. Cyan leads 64 races and Amber leads 64. Of 38,094 paired poses, 86 assignments have separate windows. Two first openings last one tick. There are three single-tick windows in total. Holding the first player on the deck leaves those first openings intact.

* Cyan 8 aiming for A against Amber 7 aiming for B gets a view at 424–427, again at 442–467 and from 562. At 427 the west edge of case 17 clears the line by just 0.1124 mm. Swapping the marks opens a continuous view at 270, 154 ticks earlier. Compare [the aimed view at 442](motion/photos/after-c8-a7-ab-c8-aim-442.png).
* Cyan 2 against Amber 3 gets a single tick at 214 on both assignments. Cyan 5 aiming for B against Amber 3 aiming for A gets a second window at 490 with just 1.1598 mm to spare. These are simulated margins, below what a screenshot can resolve.

[Moving players](motion/dewmark-sight.json) cover 208 walks and 21,522 image comparisons. All masks match, including eight one-pixel targets. The backgrounds affect the colour contrast in 4,250 pairs. Removing the artwork and restoring the original paving explains those changes. Two existing cases remain at the right edge of a 360-pixel travel view. The target is hidden at tick 555 for C8/A2 on A/B and 463 for C5/A3 on B/A. Aiming brings it into view in both releases.

The [return test](after-rain-returns.json) covers 160 door returns, 96 shelter returns, four trips and 39 patrol legs per team. [Moving sight](sight.json) kept 16,742 visible samples out of 92,160. The [four local rooms](rain-rooms.json) produced 1,989 playing snapshots, 58 bot hits on other bots and 5 on a stationary host. All three bots used a device in each session. The [24-map routes](routes.json), [bot navigation](nav.json), [movement](paths.json) and [opening results](first-arrivals.json) retain the existing layout. Ten race suites include 3,456 comparisons with 3,072 distinct starting assignments.

## Controls and performance

The [story](story/dewmark.json) covers all 12 views and 53 actions at each width, including retries, zoom, reduced motion and return. The smallest scene on a 320 × 568 screen is 138 pixels high. [Hidden tray](panels/hidden-tray.json) and [Rain gauge](panels/rain-gauge.json) remain accessible. [Keyboard](walk/walk.json) and [portrait](walk/portrait/walk.json) runs resume and restart Seed walk. The [journal](journal/receipt.json) exposes [22 walks and 76 stops](walks.json). [Forty story runs](story-checks.json) cover 19 maps. Both [desktop](tour-1120.json) and [touch](tour-320.json) retain the return views. The [audio test](audio.json) checks silent defaults, independent saved switches, mute and the waiting room.

Across the [fixed views](views.json), draw calls went from 186 to 186, ranges from 305 to 305 and vertices from 586,188 to 622,320. The [High replay](art-replay.json) uses one [16-seat recording](rain-gardens.json.gz) with 143 frames at 800 × 450. CPU submission p95 in three paired runs was 1.35, 1.7, 1.3 ms for Waypost and 1.3, 2.0, 1.35 ms for Dewmark. The [three-tier comparison](performance.json) switches multi-draw off and on within Dewmark.

Six cameras cover the lens, bird, gauge, crest, seal and cloth in the rain. Each row includes 288 readback samples per build. The columns always show the same release, even when the test order changes.

| Run | Waypost median / p95 (ms) | Dewmark median / p95 (ms) |
| --- | --- | --- |
| [First pass](inspection-first.json) | 2.85 / 5.7 | 3.0 / 6.2 |
| [Repeat](inspection-quiet.json) | 2.6 / 5.6 | 2.6 / 5.4 |
| [Swapped order](inspection-reverse.json) | 2.9 / 5.9 | 3.0 / 5.8 |
| [Later repeat](inspection-late-quiet.json) | 3.7 / 5.7 | 4.0 / 6.7 |
| [Later swapped order](inspection-late-reverse.json) | 4.1 / 6.5 | 4.4 / 6.6 |

Across five runs the p95 change ranged from -0.20 to +1.00 ms on this machine. The replay and the six views measure different workloads. The narrow browser uses emulated touch. Recognition on a physical handset, competitive play with people and network latency remain untested.

[Reproduction commands](../../../../context/TECHNICAL.md#dewmark-checks) · [Native checks](../../../qa/ParallaxArrivals/README.md#rain-gardens) · [Next map openings](cloudbell-seed.json) · [Cloudbell sight](cloudbell-sight.json) · [Cloudbell returns](cloudbell-return.json)
