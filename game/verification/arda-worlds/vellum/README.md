# Vellum · Cinder Library

Open the [photo comparison](index.html) from a local checkout. Drag the slider across the starling, switch renderers, then compare the two players’ views through the cases. [Find book five](index.html#story) works offline with screenshots. The [24-map table](index.html#worlds) shows the first clear shot for every pair of starting seats and both assignments.

In the game, choose **Explore world → Find book five** in Cinder Library. The AI counted four books. Look for the empty slot, match the loop in the starling’s beak and follow the paper moth to the schedule. For a walk to the mural, choose **Return to start → Key walk**. Both controls are available without an account.

![The runner and starling on the reading hall, before and after](art/webgl-walk.jpg)

## What changed

Wildleaf at `62a23289` is the baseline. Only Cinder Library’s map revision changed, from `458feed85505` to `f38368dc5303`. The ends and rails carry two different key stamps. The reading hall has a new mural and a short tiled approach. All 438 faces are decorative. The [art survey](art/vellum.json) checks seven regions using 72 pairs of captures, including 48 with moving players. WebGL and Canvas both show the clues.

An early runner reached the index case. Its top edge covered up to five pixels at a boot on 181 comparisons. The final strip ends at x = 12.709 m before those lanes. The [movement check](motion/vellum-sight.json) found identical body masks across 18,150 pairs and identical surface materials and heights at 10,460 route samples and 5,220 grid points. Background colour changed in 1,644 comparisons. Removing the art reproduced the original result in all of them.

## When the shot clears

The [native replay](comparison.json) samples at 60 Hz. Each interval includes both endpoints. Compare the [last blocked tick](art/webgl-ab-c6-aim-201.jpg) with the [first clear one](art/webgl-ab-c6-aim-202.jpg).

| Starting pair | First clear interval | Next clear interval | Later interval |
| --- | --- | --- | --- |
| Cyan 6 to A, Amber 8 to B | 202–220 | 245–390 | 500–698 |
| Cyan 6 to B, Amber 8 to A | 281–298 | 320–656 | — |

All 128 assignments opened before the earlier arrival. Cyan arrived first 65 times, Amber 62 times and one pair tied. Of those assignments, 95 have more than one clear interval. Four first openings last one tick. Stopping the earlier player at the deck did not change the intervals. [Movement and sight](sight.json) matched at 92,160 samples, including 51,112 visible ones.

The [return check](after-cinder-returns.json) covers both postures, 128 returns, four circuits and 17 patrol legs per team. The [four local rooms](cinder-rooms.json) recorded 2,301 in-play states, 23 bot-to-bot hits and 23 hits on a stationary host. Three bots used devices in each run. [Navigation](nav.json), [cover and ramps](routes.json), [paired starts](first-arrivals.json) and [crossings](crossings.json) cover all 24 maps. There are 3,072 unique seat assignments and 3,456 comparisons including repeated controls.

## Explore and sound

- The [story](story/vellum.json) covers nine views, two recoveries, manual zoom, reduced motion, replay and camera restoration. The [keyboard](walk/walk.json) and [touch](walk/portrait/walk.json) walks check all four stops, resume, reload and restart.
- [The journal](journal/receipt.json) lists 21 walks. The [walk comparison](walks.json) matched 8,675 camera frames at 72 stops. The [story checks](story-checks.json) cover 16 maps on a desktop and a narrow touch viewport.
- The [empty shelf](panels/empty-shelf.json) and [patched window](panels/patched-window.json) retain their postcards and exits. The [desktop](tour-1120.json) and [portrait](tour-320.json) runs also revisit the other maps.
- The [audio test](audio.json) starts with ambience and footsteps off, enables saved preferences, checks mute and closes Explore into a quiet waiting room.

## Performance and limits

The five [fixed views](views.json) still submit 155 draws. Ranges rose from 296 to 305 and vertices from 1,218,234 to 1,234,146. The [16-seat replay](performance.json) follows the same saved camera path on three detail settings. Both arms ran Vellum revision `f38368dc5303`. High p95 measured 1.75 and 1.35 ms with multi-draw off and 1.70 and 1.70 ms with it on. The [paired map replay](art-replay.json) added during Brinefold compares Wildleaf and Vellum at the same settings. It checks matching actor identities on all frames and matching sampled masks. The table below compares the two maps in six inspection views. The six dedicated views below measure the changed surfaces at 800 × 450 on High with a readback. Each row uses 288 samples per build.

| Run | Wildleaf median / p95 (ms) | Vellum median / p95 (ms) |
| --- | --- | --- |
| [First pass](inspection-first.json) | 3.9 / 5.7 | 4.05 / 5.6 |
| [Repeat](inspection-quiet.json) | 4.2 / 6.1 | 4.4 / 6.8 |
| [Swapped order](inspection-reverse.json) | 5.7 / 8.2 | 5.7 / 8.1 |
| [Isolated](inspection-alone.json) | 5.65 / 8.2 | 5.7 / 8.2 |
| [Isolated, swapped](inspection-swapped.json) | 4.1 / 7.7 | 4.4 / 8.1 |

These are local Chrome timings on a shared desktop. They include scheduling and readback costs. No physical phone, low-end mobile GPU, human match or remote latency test was performed. The 58 old marginal targets still need a physical display check. At 360 × 204 with smoothing off, 26 occupy a single pixel and 32 remain hidden. Smoothing shows all 58. The measured lanes do not cover every possible position on the floor.

[Reproduction commands](../../../../context/TECHNICAL.md#vellum-checks) · [Native test setup](../../../qa/ParallaxArrivals/README.md#cinder-library) · [Next map, Salt Archive](salt-seed.json)
