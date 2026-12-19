# Petal · Cloudbell Conservatory

[Open the comparison](index.html) in a local browser. In the game, select **Explore world → Free the vent**. Two spikes rise past the gold limit after the AI seals the roof. The growers mark their working line with a handprint. The wheel under the raised glass petal has three spokes. A butterfly escapes in the warm air.

Follow **Wall → Gate → Two → Dials → Blue → Wheel → Three → Wind**. Try **One**, **Red** and **Two** at the three questions to see the recovery routes. After returning to the start, take Overflow walk from the copper cups to the nursery bench.

[Pressure trace](art/webgl-clamp.jpg) · [Twin dials](art/webgl-gauges.jpg) · [Vent wheel](art/webgl-wheel.jpg) · [Butterfly](art/webgl-butterfly.jpg) · [At the cabinet](art/webgl-pressure-north.jpg)

## What changed

The reference is Dewmark at `1dcc87b5`. Only Cloudbell Conservatory has a new map revision, `93308ce3e0bc479fef3a93530a3f6041d315589b1ed01ddd403f8eab48186a9a`. Each of the four paintings sits on an existing opaque pane. The stamp on the pressure cabinet fits just above the original slot. The two end panels turn inward by 85 mm along the wall to keep both gold rails visible. The handprint and the cross give the player a second way to distinguish the needles.

The [art test](art/petal.json) covers 451 new decorative faces. WebGL and Canvas each contribute 12 direct views, 60 moving views and 20 held views. All 290 required regional checks pass. The smallest required detail is the cabinet mark in Amber 7’s view at 279–286. It retains at least 191 distinct pixels in WebGL and 216 in Canvas before downsampling. At tick 1006 Cyan 6 sees the rim of the west plate. Read the hand from [the stone course](art/webgl-west-plinth.jpg).

The original [lighting and camera controls](lighting.json), [static rendering](static.json) and [Canvas fallback](fallback.json) cover all 24 maps. The other 23 maps keep identical JPEGs in [both crossing directions](crossings.json) and [at cover](retained/cover.json).

## Sight and movement

[Compare moving and held arrivals at the same tick](index.html#hold). Both cameras aim at the opponent. The simulation runs at 60 Hz. The rendered rival uses the 20 Hz observation history. A clear centre shot can precede the rival’s appearance on screen. Conversely a visible shoulder can accompany a blocked centre shot.

| Seats | Cyan target | Amber enters | Both run | Amber holds | Delay |
| --- | --- | --- | --- | --- | --- |
| C6 / A6 | A | 885 | 950 | 954 | 4 ticks |
| C6 / A6 | B | 885 | 941 | 954 | 13 ticks |
| C6 / A4 | A | 950 | 953 | 954 | 1 tick |
| C6 / A4 | B | 950 | 953 | 954 | 1 tick |

The [native comparison](comparison.json) covers 45,044 positions. Cyan enters first in 63 runs and Amber in 65. These four cases are the only ones that first clear after arrival. All 124 earlier openings stay fixed when the first arrival stops. The 42 assignments with multiple windows also match. In the [six-tick gap](index.html#sight) for C6/A7, the sightline clears the pressure cabinet at 280 and meets the east wall at 286. It reopens around the north wall at 1006.

From Cyan 6 at tick 950, [moving Amber 6](motion/photos/after-c6-a6-ab-c6-aim-950.png) covers 459 pixels and [stationary Amber 6](motion/photos/after-c6-a6-ab-c6-parked-950.png) covers one. The [actor comparisons](motion/petal-sight.json) preserve all 17,712 masks, including 61 one-pixel readings. Changes in background contrast in 714 pairs disappear when the new mesh is removed. The 144 local walks cover both northern corners, the four door jambs and both cabinets. Floor material and height match across 9,832 sampled positions and 15,953 grid points. Compare the corner [before](motion/photos/before-north-west-north-SS-out-16.png) and [after](motion/photos/after-north-west-north-SS-out-16.png).

The [return test](after-cloudbell-returns.json) checks 256 protected starting directions, 128 door returns, 96 shelter returns, four circuits and 41 patrol legs per side. [Moving sight](sight.json) retains 6,760 visible samples out of 92,160. In [four local rooms](cloudbell-rooms.json), all twelve bots moved and used a device. Across 3,694 playing snapshots, bots landed 63 hits on bots and 0 on a stationary host. The [routes](routes.json), [bot navigation](nav.json), [walking paths](paths.json) and [first arrivals](first-arrivals.json) retain the original timings. Ten race suites cover 3,456 comparisons with 3,072 distinct starting assignments.

## Controls and performance

The [story](story/petal.json) covers all 12 views and 53 actions per width with retries, zoom, reduced motion and return. At 320 × 568 the smallest view is 138 pixels high. [Twin gauges](panels/twin-gauges.json) and [Roof vent](panels/roof-vent.json) remain available independently. [Keyboard](walk/walk.json) and [portrait](walk/portrait/walk.json) runs resume and restart Overflow walk. The [journal](journal/receipt.json) exposes [22 walks and 76 stops](walks.json). We also checked a layout without the nursery. [Forty-two story runs](story-checks.json) cover 20 maps. Both [desktop](tour-1120.json) and [touch](tour-320.json) retain the return views. The [sound test](audio.json) covers silent defaults, independent saved settings, mute and the waiting room.

Across the [fixed views](views.json), draw calls went from 342 to 342, ranges from 677 to 687 and vertices from 944,088 to 951,498. The [High replay](art-replay.json) uses one [16-seat recording](cloudbell-conservatory.json.gz) with 142 frames at 800 × 450. CPU submission p95 in three paired runs was 2.12, 2.51, 1.9 ms for Dewmark and 3.25, 2.15, 1.96 ms for Petal. The [three-tier comparison](performance.json) switches multi-draw off and on within Petal.

At the same 130 replay timestamps, p95 of the per-frame median rose from 1.90 to 2.05 ms. The first replay ran alongside browser checks. A [second run](repeated-high.json) on the same tape with fewer concurrent checks measured 1.70 ms for Dewmark and 1.60 ms for Petal. Both runs kept the same actor masks and the same count of changed world pixels. These submission times exclude display latency. Six inspection cameras face the trace, gate, gauges, west corner, wheel and butterfly. Each row includes 288 readback samples per build. The columns always show the same release, even when the test order changes.

| Run | Dewmark median / p95 (ms) | Petal median / p95 (ms) |
| --- | --- | --- |
| [First pass](inspection-first.json) | 4.0 / 6.6 | 3.8 / 6.6 |
| [Repeat](inspection-quiet.json) | 5.0 / 18.4 | 4.7 / 17.8 |
| [Swapped order](inspection-reverse.json) | 3.9 / 8.9 | 3.85 / 8.8 |
| [Later repeat](inspection-late-quiet.json) | 5.0 / 8.1 | 5.3 / 8.2 |
| [Later swapped order](inspection-late-reverse.json) | 4.9 / 8.6 | 4.95 / 8.4 |

Across five runs the p95 change ranged from -0.60 to +0.10 ms on this machine. The replay and the six views measure different workloads. The narrow browser uses emulated touch. Recognition on a physical handset, competitive play with people and network latency remain untested.

[Reproduction commands](../../../../context/TECHNICAL.md#petal-checks) · [Native checks](../../../qa/ParallaxArrivals/README.md#cloudbell-conservatory) · [Next map openings](frostwheel-seed.json) · [Frostwheel sight](frostwheel-sight.json) · [Frostwheel returns](frostwheel-return.json)
