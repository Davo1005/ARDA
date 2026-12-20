# Skiff · Saffron Tideworks

[Open the game](http://127.0.0.1:5081/?world=saffron-tideworks) and choose **Skip trailer → Explore world → Deliver case**. The medics use a pair of white stripes to identify the clinic supplies. Tap a case, press its number or use the labelled buttons. The winch lifts the middle case onto the boat. Close the shutter before sailing past the AI eye.

[Watch the crossing](replay/crossing.webp) · [Interception](replay/caught-2.webp) · [Clinic postcard](story/webgl-1120-motion-postcard.png) · [Small-screen postcard](story/webgl-320-still-postcard.png)

| Apron before the model | Load the case | Arrival |
| --- | --- | --- |
| ![The original wheel and controls](story/before-room.webp) | ![Three cases on the conveyor](story/after-skiff.webp) | ![Two medics at the clinic pier](story/after-delivered.webp) |

**Middle → Shutter → Sail** delivers the case. If the scanner sees the boat, choose **Shutter → Sail** or retry loading. **Replay** repeats the crossing. **Again** returns to case selection. Reduced motion shows each settled position immediately. **Return to start** restores the previous camera and zoom. The original **Free the case → Locker → Badge → Two → Middle → Vane → Unlatch** still offers both original choices and now opens **Deliver case**.

The [recording](replay/replay.json) keeps 209 distinct frames rendered by the game. The [same empty apron](story/after-room.webp) remains pixel-identical outside the story. The [five browser runs](story/tour.json) checked 29 states each, including both entries, all three cases, intercepted and successful trips, replay, both zooms, touch emulation, number keys and Canvas fallback. The [320 px view](story/webgl-320-still-cargo.jpg) keeps the three targets at least 44 px wide and high. The camera area grew from 103 to 199 CSS pixels high during layout review. See the [original story](original/tideprint.json), [Salt walk](walk/walk.json), [portrait controls](walk/portrait/walk.json) and [shared controls on Rain Gardens and Salt Archive](shared.json).

## Visibility

[Compare the small-screen crops](readability/after/samples.png). These measurements use desktop Chrome at 360 × 204, High detail, with smoothing off and on. A pixel of the held item can change the colour even if the body remains hidden. Recognition on a physical handset is untested.

| Test | Damage samples | Colour off / on | Body off / on |
| --- | ---: | ---: | ---: |
| Previously recovered stationary samples | 25 | 0 / 25 | 0 / 3 |
| Remaining stationary A7 to C5 misses | 10 | 0 / 0 | 0 / 0 |
| C8 controls | 34 | 34 / 34 | 34 / 34 |
| A7 to C5 moving at the simulated position | 90 | 67 / 85 | 67 / 67 |
| Same sequence with C5 presented from 20 Hz updates | 90 | 36 / 52 | 36 / 36 |

All 44 blocked controls stayed hidden. The Cinder Library control gained four pixels of the carried item alone. The [original](readability/before/readability.json) and [current](readability/after/readability.json) measurements agree across 1,148 combinations. Smoothing remains opt-in.

In the [230 native shots](native/after-saffron-readability-summary.json), both players step sideways at 3 m/s after six acceleration frames. Across ten stance and aim combinations the native shot first reaches C5 at the origin and stays clear through +400 mm. Collision reaches the locker at one end of the path and the neighbouring cover at the other. Six blocked traces miss the static opaque triangles at the corners of 19 and 20. None of the 90 successful traces crosses those triangles. The six edges still need visual review.

For all five standing samples at +350 mm, [omitting A5 in the renderer](readability/after/occlusion.json) restores C5. Omitting A3 leaves the target hidden. The full room still registers the hit. This test uses 160 comparisons and leaves the room roster, damage and cover intact.

The [arrival sweep](native/comparison.json) covers both teams, 128 assignments, 30,438 samples and two 41-leg patrols. [Visibility checks](motion/skiff-sight.json) match at 34,248 paired readings, 18,260 floor lookups and 96 photo pairs. Review the [locker](motion/photos/after-locker-south-CC-out-119.png), [south ramp](motion/photos/after-drain-south-CC-out-74.png), [north ramp](motion/photos/after-drain-north-SS-out-29.png) and [conveyor](motion/photos/after-conveyor-east-SS-out-57.png). The [26,184-shot check per build](legacy-damage.json), [vane](fixtures/telltale.json), [returns](saffron-return.json) and [four bot rooms](saffron-rooms.json) give independent controls.

## Performance

[Pass one](small.json) and [repeat](small-repeat.json) used 360 × 204 desktop WebGL, alternating four passes per setting at High. Times below are milliseconds through a synchronous finish and one-pixel readback. The first two rows compare smoothing off / on. The last compares the same apron at 2× without / with the animated model, smoothing off for both. The change column is the median paired difference at corresponding positions.

| Scene | p95 one | Change | p95 repeat | Change |
| --- | --- | ---: | --- | ---: |
| A7 lateral pass | 9.3 / 13.9 | 0.675 | 8.6 / 14.5 | 5.35 |
| Library turn | 7.6 / 12.6 | 2.35 | 8.1 / 12.9 | 2.025 |
| Clinic crossing | 2.4 / 3 | 0.65 | 4.7 / 5.5 | 0.7 |

[Six old cameras](inspection.json) at 800 × 450 and both zooms measured 288 frames each, p95 8.3 / 8.4 ms. The [16-seat replay](art-replay.json) used the same 143-frame recording three times on High. Whole-frame p95 was 2.7 / 3.44 ms with a paired median change of 0.0 ms. Sampled world colours, active actor IDs and both occlusion masks matched. These are desktop measurements. Physical handset performance, heat and recognition still require a device.

## Release

[Atlas](atlas.json) · [Desktop atlas](atlas/1120-saffron-tideworks-machine.jpg) · [Portrait atlas](atlas/320-saffron-tideworks-machine.jpg) · [Package hashes](release.json) · [Reproduction steps](../../../../context/TECHNICAL.md#skiff-checks)

Compared with Wellmark (`341ebe0c`), only Saffron Tideworks changed revision, from `e04b3299` to `22f5318a`. The release keeps [all 24 cover views](retained/cover.json), [team approaches](routes.json), [2,368 successful bot visits](nav.json), [286 directed routes with 196,788 matching frames](paths.json), [24 camera returns](departures.json), [lighting](lighting.json), [static views](static.json) and [92,160 sight probes](sight.json). Ten opening suites cover 3,456 races. [Audio checks](audio.json) preserve silent first use and saved settings.
