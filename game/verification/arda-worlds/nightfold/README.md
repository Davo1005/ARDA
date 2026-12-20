# Nightfold · Cinder Library

[Play locally](http://127.0.0.1:5081/?world=cinder-library) · [Watch the moth fly](replay/flight.webp) · [Beam interception](replay/caught-2.webp) · [Postcard](story/webgl-1120-motion-postcard.png)

Choose **Skip trailer → Explore world → Fold moth**. Pick the wings with two gold stars, bend the beam with the violet glass and fly to the receiver. When the moth lands, count the round lamps above the roofs. **Middle → Tilt glass → Fly → Three** delivers the schedule. Tap the wings or press 1, 2 or 3. Try flying before turning the glass. A wrong count leaves the lights on so you can look again. **Replay** repeats the flight and **Again** opens the book.

| Original courtyard | Book five | Three replies |
| --- | --- | --- |
| ![Empty courtyard](story/before-room.webp) | ![The open book](story/after-wings.webp) | ![A town answering the binders](story/after-sent.webp) |

Start at **Find book five → Shelf → Four → Ring → Signal → Window → Send** to reach the [original ending](original/safe-320.jpg). Both existing choices remain. [Five runs](story/tour.json) each cover 34 states with WebGL or Canvas, keys, touch emulation, both zooms, wrong seals, the scanner, retries and return. At 320 × 568 the final toolbar leaves 186 CSS pixels for the scene, up from 90 in the first prototype. [Wings](story/webgl-320-still-fold.jpg) · [Reply](story/webgl-320-still-lanterns.jpg). [Reduced motion](replay/replay.json) skips to the last frame of each stage. The recording preserves 191 distinct WebGL frames.

[Original story](original/vellum.json) · [Key walk](walk/walk.json) · [Portrait](walk/portrait/walk.json) · [32 unchanged views](panels/panels.json) at both magnifications · [Saffron](shared/skiff/tour.json) and [Salt Archive](shared/wellmark/tour.json) controls

## Visibility

[View the crops](readability/after/lantern.png) and compare the [previous](readability/before/motion.json) and [current](readability/after/motion.json) camera samples. A7 and C5 strafe at 3 m/s. Each input step advances them 50 mm. Each cell below counts damaging samples with at least one changed colour pixel. Body measurements omit the held object while preserving pose. Settings are smoothing off / on at 360 × 204 High on desktop Chrome.

| Test | Hits | Any colour | Body |
| --- | ---: | ---: | ---: |
| [Stationary](readability/after/static.json) | 540 | 368 / 540 | 328 / 343 |
| Moving at simulation time | 36 | 33 / 35 | 31 / 30 |
| Moving at displayed position | 36 | 11 / 15 | 1 / 1 |
| Aim 14 only, simulated | 8 | 7 / 8 | 6 / 6 |
| Aim 14 only, displayed | 8 | 2 / 2 | 0 / 0 |

All 2,744 comparisons match Skiff. The 96 stationary blocked controls stayed hidden. Of 172 new stationary signals, 154 showed only equipment. Three previously visible single body pixels disappeared. Smoothing remains optional and off by default.

[The signed traces](native/after-cinder-readability-summary.json) show why a clear shot can coincide with a hidden target. Aim 14 is offset 324 mm. At the origin it clears the shelf by 51 mm. The line between body centres enters the same shelf by 311 mm. At 20 Hz the displayed C5 trails by 150 mm and that overlap grows to 477 mm. All four stances hit at 0 and +50 mm. At +100 mm the shot clips wall 4. Sixteen blocked samples near shelf 19 miss opaque triangles. All 36 damaging traces clear them. Review the corner separately from presentation delay.

[Both teams](native/comparison.json) retained 128 assignments, 21,232 samples and two 17-leg patrols. [18,150 comparisons](motion/nightfold-sight.json) include the [north shelf](motion/photos/after-books-north-SS-out-66.png) and [south shelf](motion/photos/after-books-south-CC-out-120.png). All 72 photo pairs match. [129,056 shots per build](legacy-damage.json) found no new damage. [Door returns](cinder-return.json) · [Four bot rooms](cinder-rooms.json)

## Performance

[Before](readability/before/timings.json) and [after](readability/after/timings.json) timings are desktop milliseconds through WebGL finish and readback. Each tier uses 184 frames per setting. The paired change is the median cost of enabling smoothing.

| Tier | Before p95 off / on | Change | After p95 off / on | Change |
| --- | --- | ---: | --- | ---: |
| High | 7.9 / 12.2 | 2.2 | 8.7 / 15.2 | 1.8 |
| Balanced | 8.8 / 8.4 | 1.45 | 6.7 / 8.7 | 1.5 |
| Low | 7 / 12.7 | 1.4 | 11.2 / 15 | 1.7 |

[Flight](flight.json) at 2× High measured p95 3.1 ms in the courtyard and 6.6 ms with animation. [Six familiar views](inspection.json) at 800 × 450 measured 7.5 / 7.4 ms over 288 samples each. The [16-seat replay](art-replay.json) measured p95 2.44 / 3.32 ms with a paired median difference of 0.1 ms. Colours, actor IDs and depth masks matched on all 143 frames. These measurements vary with desktop load. Recognition, heat and performance on a physical phone remain untested.

## Release

Only Cinder Library changed revision from f38368dc to c6cea775. All 24 maps passed [team approaches](routes.json), [cover](retained/cover.json), [2,368 bot visits](nav.json), [286 routes with 196,788 matching frames](paths.json), [22 walks](walks.json), [camera returns](departures.json), [static views](static.json), [lighting](lighting.json) and [audio](audio.json). The [92,160 sight probes](sight.json) and 3,456 races retained the opening routes.

[Release hashes](release.json) · [Atlas](atlas.json) · [Desktop](atlas/1120-cinder-library-machine.jpg) · [Portrait](atlas/320-cinder-library-machine.jpg) · [Reproduce](../../../../context/TECHNICAL.md#nightfold-checks)
