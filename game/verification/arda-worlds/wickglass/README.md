# Wickglass · The night line

[Play the photo story](index.html) · [Compare the lamp](index.html#inspect) · [Separate the obstructions](index.html#controls) · [Open the local game](http://127.0.0.1:5081/?world=lisbon)

## Find the night shift

Select **Explore world → Light path** at Cerulean Lift. You can also deliver the parcel in [Carry supplies](../handline/index.html) and join the [night shift](night/entrance-320.jpg) on the last screen.

1. Inspect the [gold arrows](night/gold-320.jpg) at the market lamp. The [red eye](night/red-1120.jpg) belongs to the AI.
2. Choose **Three**. The filigree lights up around a [crescent](night/moon-1120.jpg). Choose **Moon** to find the tile workshop.
3. Send the spare cell to the **Clinic**. The wheels climb the rail while the cabin stays level. Follow the five **Stars** up the painted stairs.
4. **Replay** repeats the trip. **Return to start** restores the original camera and zoom.

[All 22 choices](night/wickglass.json) passed on a desktop keyboard and in touch emulation at 320 × 568. The smallest recorded scene was 138 px high. [Step through the tram](index.html#reply) in WebGL or Canvas. [Recorded frames](film/tram.json) verify the ride, alarm, illuminated lamp and final states for reduced motion. These effects run only in Explore. [Audio checks](audio.json) retain silent ambience and footsteps on first launch and respect saved preferences.

## What the post blocks

The [granite foot](art/webgl-feet-2x.jpg) is 44 cm wide. Its tiled faces and tapered cap identify the occupied square. The painted surface stands at most 4 mm proud of the base. The old green shaft still measures 10.5 cm across and the collision volume remains 44 cm across. [Dimensions](geometry.json) · [Native routes and contacts](native/wickglass-navigation.json).

**There is still a gap above the base.** Of 2,376 tested torso lines passing through the collision volume, 577 meet the narrow post and 1,799 miss its visible shaft. Filling the entire square up to the lamp head changed 132 of 360 focused actor masks in the diagnostic test. The base treatment leaves the shaft intact. All 94,668 server-clear samples remain clear of the marker and post.

| At 60 ticks per second | Result in both team assignments |
| --- | --- |
| [C8 looking uphill at tick 28](art/crop-webgl-ab-c8a6-c8-aim-28-parked.jpg) | The shot aimed at A6 hits A3 first. The actual lamp leaves 78 measured pixels of A3 in the 800-wide control. A [solid post](motion/photos/before-collision-c8-occupied-a3-28.png) leaves 20. |
| [A6 looking downhill at tick 36](motion/photos/after-actual-a6-occupied-c8-36.png) | A3 hides C8 from A6 at ticks 36–39. [Remove only A3](motion/photos/after-actual-a6-without-a3-c8-36.png) and C8 returns with 75, 82, 85 and 83 pixels. |
| [C8 at tick 38](art/crop-webgl-ab-c8a6-c8-aim-38-parked.jpg) | A3 receives the shots at 28 and 36–38. Removing only A3 restores all four hits to A6. |
| [C8 at tick 39](art/crop-webgl-ab-c8a6-c8-aim-39-parked.jpg) | A6 now reaches the shot first. |

The [visibility study](motion/wickglass-sight.json) covers 11,178 pairs, 5,259 with visible actors in each build. No colour or mask readings changed. The [art study](art/wickglass.json) adds 220 image pairs and 100 crops. All 160 aimed comparisons retain the same actor pixels. Visibility can be limited even on clear shots. For example, only three pixels of C8 show in the reverse Canvas sample at tick 28. These measurements use different camera and mask settings from the 800-wide controls.

## Release checks

The [previous build](../gullwing/README.md) is `e226c905`. Only Cerulean Lift received new artwork. The first draft dropped the marker when the far bank finished loading. The published scene now attaches the decoration after that step. Native checks verify both image outcomes and the browser tests check the loaded scene.

- [Both teams](native/wickglass-navigation.json) completed 200 routes, 28 room visits, 16 ramp and level crossings and 352 story approaches. The deck split remains 63 to 65. The [damage](native/damage.json) and [moving sight](native/sight.json) tests cover 137,776 stationary shots per build and 92,160 sight samples. Eight local rooms tested bots in both modes.
- [All 24 worlds](index.html#routes) retain their [opening routes](balance.json), [cover](routes.json), [bot paths](nav.json) and [286 camera paths](paths.json). Ten reports cover 3,456 matched races. [Starting stories](departures.json) and [the bakery walk](walk/walk.json) return to the expected views.
- The [High replay](art-replay.json) stayed at a 1.1 ms median. Its p95 changed from 2.30 to 2.34 ms. This tape misses the new artwork in the sampled frames. Use the focused comparisons below for the affected views. The [repeat](art-late.json) stayed at a 1.0 ms median and p95 rose from 2.24 to 3.14 ms. A separate [five-round replay](quiet.json) measured 1.3 to 1.2 ms at the median and 5.10 to 4.73 ms at p95. · [Three quality levels](performance.json) · [Input tape](lisbon.json.gz)

The table orders the earlier release first in both run orders. Each inspection has 240 desktop samples at 800 × 450 High with readback.

| Views | Median in ms | p95 in ms |
| --- | ---: | ---: |
| [Lamp and workshop](marker-cost.json) | 8.30 → 8.30 | 15.2 → 15.6 |
| [Lamp and workshop, reverse order](reverse-marker-cost.json) | 7.85 → 8.10 | 14.5 → 14.2 |
| [Clinic and stairs](inspection.json) | 8.8 → 9.3 | 17.5 → 16.0 |
| [Clinic and stairs, reverse order](reverse-inspection.json) | 8.8 → 9.0 | 18.5 → 20.3 |

After the other browser suites finished, a [separate lamp test](quiet-lamp.json) measured median 11.4 to 12.1 ms and p95 27.9 to 26.6 ms. The [reverse run](reverse-quiet-lamp.json) measured median 14.70 to 15.95 ms and p95 30.2 to 34.0 ms. The large shifts in both builds make it difficult to attribute a specific cost to the artwork. The higher candidate medians warrant follow-up. Physical handset visibility and timing remain open. [Reproduce the checks](../../../../context/TECHNICAL.md#wickglass-checks) · [Gallery results](gallery.json)
