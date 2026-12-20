# Kitewire · Opal Viaduct

[Fly the signal offline](index.html) or [open the game](http://127.0.0.1:5081/?world=opal-viaduct). Choose **Skip trailer → Explore world → Fly signal**. You can also join at the stranded car after **Find the kite**. To see the old and new releases from either team’s approach, use the [24-world board](index.html#routes).

## The crew’s warning

The AI still clears the damaged line. Find the post matching the two holes on the reel, follow the weather vane and identify the emblem. A wrong pull lets the string go slack. You can recover without restarting. The drone follows the kite while the crew raises two flags below the car.

![Two raised flags under the car and the watch lens following the kite](film/webgl-safe-5000.jpg)

- The [route graph](geometry.json) has nine stops and 18 choices. [Touch and keyboard](sky/kitewire.json) covered every edge, both entry points, manual zoom, reduced motion, return and changing worlds. [The original story](story/waypost.json) still works.
- [Flight frames](film/flight.json) sample five seconds at 125 ms intervals in WebGL and Canvas. The star appears before the flags. Reduced motion goes directly to each settled scene. The shot and the moving sail disappear on exit. Match rendering has no signal.
- At 320 × 568, adding the third action squeezed the view to 90 px in the [first build](toolbar-before-320.jpg). Wrapping the two navigation labels restored [138 px](toolbar-after-320.jpg). [Toolbar measurements](toolbar.json) include 360 and 390 widths. All five buttons retain 44 px targets. The two builds used for this layout check differ only in the stylesheet. All other before/after pairs compare Wickglass with Kitewire.

## Reading the posts

[Change distance and resolution](index.html#controls). The near plate has a teal ring and one dark punch. The far plate has two gold bars separated by a dark gap. All seven punched shapes remain. Post 29 keeps its bare east face.

| A8 view toward post 30 at 36.83–36.85 m | Wickglass | Kitewire |
| --- | ---: | ---: |
| Opposite warm and cool colours, six rendering modes | 0/36 | 36/36 |
| Visible divider meeting the 32-level threshold | 0/36 | 22/36 |
| Minimum pixels per hole, WebGL at 1280 | 1 | 6 |
| Both holes sampled, WebGL at 640 | 2/6 | 6/6 |

See the [1280 crop](marks/crop-30-webgl-1280-ab-a8-aim-42.jpg) and [all six modes](marks/marks.json). At 360 × 204 the far plate spans about 2.85 pixels. Neither punch counting nor the divider is a reliable clue at that width. The colour test measures recorded samples. Player recognition still needs a playtest. These are desktop Chrome measurements and phone-sized simulations. A physical handset remains untested.

## Cover and movement

- Compare [ticks 42, 43 and 44](index.html#inspect). At 44 post 30 stops the shot although part of the rival remains visible. In the separate three-player controls, C8 hits A1 at tick 8 and A3 hits C3 at tick 112. The [native checks](native/kitewire-navigation.json) preserve all 828 recipient checks, 92,160 moving sight samples, 256 protected start pairings, 112 directed routes, 24 crossings, 192 door returns and 96 shelter returns. Four 90-second rooms per publication kept three bots active each.
- [Visibility](motion/kitewire-sight.json) covers 17,712 paired actor masks and 9,728 floor samples. [The camera gallery](art/kitewire-gallery.json) adds 414 alternate recipient checks and 216 staged passes near the bench. No sampled actor mask changed. Changing the artwork explains all 1,440 changed main readings.
- Both movement policies retained all 86,116 clear segments out of 141,594 each. The bench intersects 84 segments that were already blocked. In each policy, 135 blocked segments still miss the visible geometry. [The recorded entry and exit coordinates](native/opal-edges.json) isolate 69 at cover 27 and 40 at cover 23. Start with 27. Keep clear lines, routes and the one-tick openings intact.
- Across 24 maps, [286 directed walks](paths.json) match over 196,788 frames. The [22 guided walks](walks.json) match over 9,002 camera frames. All 3,456 opening races across ten files match. [Background audio and footsteps](audio.json) start off and follow the player’s choices.

## Next experiment at cover 27

An [offline model](native/corners.json) places three vertical strips between 1.14 and 1.28 m on the existing faces at z = −10.125 and −10.875. A 10 mm strip intersects 47 of the 69 unexplained stops, 15 mm reaches 64 and 20 mm reaches all 69. Both policies retain 86,116 clear lines each. The game still renders the original corners. A visual prototype needs to check actor silhouettes and the 66 other residuals.

| X and Z corner (metres) | Recorded stops | Check at 60 Hz |
| --- | ---: | --- |
| 6.8, −10.125 | 12 | C3/A6 BA, tick 236 |
| 9.2, −10.875 | 35 | C6/A1 AB, tick 548 |
| 9.2, −10.125 | 22 | C4/A8 AB, tick 403 |

The separate blocked C6/A7 probe at tick 388 crosses cover 26. That pair has an opening for one tick at 389. Reproduce the corner trial from the repository root with `node game/qa/ParallaxArrivals/opal_corners.mjs game/verification/arda-worlds/kitewire/native`.

## Timing and reproduction

The 129-frame High replay had p95 of 1.4 → 1.4 ms [initially](art-replay.json), 1.6 → 1.5 ms [on repeat](art-late.json) and 1.5 → 1.6 ms [over five rounds](quiet.json). [Batching](performance.json) also covers Balanced and Low. The paired frames retained actor IDs, both actor masks and static alpha.

The first 800 × 450 [inspection](inspection.json) rose from 9.4 to 10.9 ms p95. [Reversing the order](reverse-inspection.json) gave 6.0 ms for each. A repeat gave [8.0 → 7.7 ms](quieter-inspection.json) and [5.9 → 5.7 ms](quieter-reverse.json) in reverse order. Timing varies with load. These figures describe these runs on one desktop.

[Check a new computer](../../../../context/START-HERE.md) · [Repeat the tests](../../../../context/TECHNICAL.md#kitewire-checks) · [Offline gallery checks](gallery.json)
