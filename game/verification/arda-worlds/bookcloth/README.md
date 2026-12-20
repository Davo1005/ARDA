# Bookcloth · Cover in Cinder Library and Saffron Tideworks

[Compare the photographs](index.html) in a local browser. Choose the bookcase or either locker, change the angle and drag the divider. The [24 matching camera pairs](details/corners.json) use 960 × 540 WebGL and Canvas. The [viewer test](details/viewer.json) opens all 48 pictures at both widths.

| Location | Nightfold | Bookcloth |
| --- | --- | --- |
| [Cinder Library](http://127.0.0.1:5081/?world=cinder-library) | ![Bookcase before](details/before/book-face-webgl.png) | ![Key and stitching](details/after/book-face-webgl.png) |
| [Saffron Tideworks](http://127.0.0.1:5081/?world=saffron-tideworks) | ![Bare end of the north locker](details/before/north-end-webgl.png) | ![Copper clinic seal](details/after/north-end-webgl.png) |
| South locker | ![South approach](details/before/south-lane-webgl.png) | ![Seal at the far end](details/after/south-lane-webgl.png) |

## Contact

The binders’ gilt key and stitched corner show where the shelf stops a shot. The two white bands on the clinic seals identify the medical cases. The first broad strips obscured some views. The release uses narrow ties and leaves server cover, player movement and timing intact.

| Native check | Formerly unmarked stops now covered | Clear shots retained | Earlier visible surface on a blocked shot |
| --- | ---: | ---: | ---: |
| [Bookcase 19](cinder/native/edge-hits.json) | 16 / 16 | 36 / 36 | 4 |
| [Lockers 19 and 20](saffron/native/edge-hits.json) | 6 / 6 | 90 / 90 | 14 |

The original tests move 50 mm per tick. The [denser test](intervals.json) interpolates finite torso-to-cylinder segments in 1 mm increments. It runs the room trace against static triangles, including every original pose. The intermediate probes measure geometry only.

| World | Probes | Open | Original gaps | Filled | Remaining |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cinder Library | 17,616 | 2,068 | 192 | 156 | 36 |
| Saffron Tideworks | 11,010 | 4,348 | 582 | 208 | 374 |

No previously open line gained an obstruction in this sweep. The 410 remaining samples fall along the same corners. Each lane in the report gives the inclusive millimetre ranges for the next review. [Library room damage](cinder-damage.json) and [harbour room damage](saffron-damage.json) show no new damage across 155,240 shots per build.

## Visibility

The exact silhouette test **failed on 340 of 52,398 views**. Removing just the new trim restored all 1,344 changed measurements. The separate visibility check retained every sampled visible or hidden state and each first and last visible tick. A small part of some characters is now behind the metal. Both results are recorded.

| Motion capture | Changed masks | Largest pixel loss in one view | Review |
| --- | ---: | ---: | --- |
| [Cinder](cinder/motion/bookcloth-sight.json) | 123 / 18,150 | 358 → 354 | [Bookcase pixels](cinder/motion/edge-pixels.json) |
| [Saffron](saffron/motion/bookcloth-sight.json) | 217 / 34,248 | 1,407 → 1,402 | [Locker and ramp pixels](saffron/motion/edge-pixels.json) |

A separate 360 × 204 run compared 4,050 stationary, moving, delayed and teammate views. None lost a visible pixel location. [Eight smoothed C8 views](readability/after/saffron-fixed-comparison.json) changed opacity slightly. The backdrop changed colour readings in 726 cases. All 140 blocked controls remained hidden. [Cinder stationary](readability/after/cinder-fixed-comparison.json) · [Cinder movement](readability/after/cinder-native-comparison.json) · [Displayed positions](readability/after/cinder-delayed-comparison.json) · [A5 control](readability/after/saffron-team-comparison.json). These desktop measurements do not establish recognition on a physical phone.

## Performance and release

Desktop Chrome at 800 × 450 on High. The table shows p95 milliseconds before / after. Each world uses 288 inspection samples and three runs of the same 143-frame, 16-seat match. Actor IDs, depth and uncovered masks matched on these two match recordings. The movement tests above cover other angles.

| Map | Six inspection cameras | Match replay |
| --- | ---: | ---: |
| [Cinder](cinder-inspection.json) | 8.2 / 8.1 | [3.6 / 3.1](cinder-replay.json) |
| [Saffron](saffron-inspection.json) | 7.7 / 7.9 | [2.94 / 2.4](saffron-replay.json) |

Both sides retained their [approaches](routes.json), [cover views](retained/cover.json) and [2,368 bot visits](nav.json). [All 286 directed routes](paths.json) matched over 196,788 frames. Each map passed 92,160 sight probes, four native bot rooms and the return circuits. [Lighting](lighting.json), [audio preferences](audio.json), [22 guided walks](walks.json), [24 story returns](departures.json), [paper moth](cinder/story/tour.json) and [clinic delivery](saffron/story/tour.json) were checked. Only these two map revisions changed. The atlas retains all 72 camera positions.

[Hashes](release.json) · [Atlas](atlas.json) · [Reproduce](../../../../context/TECHNICAL.md#bookcloth-checks)
