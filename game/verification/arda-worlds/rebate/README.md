# Rebate · The north shutter at Spindle Quay

[Compare both sides of the lane](index.html) · [Step through the body masks](index.html#trace) · [Inspect the shutters](index.html#court) · [Run the checks](../../../../context/TECHNICAL.md#rebate-checks)

**Amber 5 now sees the first edge of Cyan 5 on the tick the server first allows a centre shot.** In the comparison, choose Amber view at tick 97. Look just left of centre where the timber meets the dark hull of the boat. Compare ticks 96 and 98. Switch the runners’ objectives to repeat the approach.

![Amber 5 on tick 97 before and after, four times magnification](art/crop-webgl-ab-c5a5-a5-aim-97.jpg)

## What changed

The north shutter of the auction hall has an oak panel, cedar rails and a diagonal brace. Its maximum projection past the east wall fell from 136 to 54.4 mm. Its width, height and four-metre doorway are unchanged. The [geometry comparison](geometry.json) restores just 56 vertex coordinates to recover the previous scene meshes, instances, map and frontline data exactly. The 42 affected faces keep the same materials. The south leaf stays in place.

At torso height the old brace crossed the shot line by 72.85 mm. An intermediate 65% profile recovered the visible edge but still overlapped that line by 25.25 mm. The final 40% profile clears the brace by 8.75 mm at tick 97. The [native shot profile](rebate-navigation.json) measures horizontal clearance at 1.21 m. The server wall blocks the previous tick and clears by 5.01 mm at 97, just as it did in Tidemark.

| Amber 5 looking toward Cyan 5 | 96 | 97 | 98 |
| --- | ---: | ---: | ---: |
| Body mask, 640 columns, smoothing off | 0 → 0 | 0 → 12 | 5 → 16 |
| WebGL colour difference | 0 → 0 | 0 → 40 | 17 → 53 |
| Canvas colour difference | 0 → 0 | 0 → 8 | 3 → 8 |

Each cell compares Tidemark to Rebate in pixels. The [body mask](motion/rebate-sight.json) excludes boot shadows. [The 12 samples](motion/episode.json) are left of the reticle, at columns 313–315 and rows 180–185. The [colour tests](art/rebate.json) include equipment and shadow and use different buffer sizes. At 360 columns with smoothing off, the first visible body edge covers five pixels. Both objective assignments agree. The rival stays visible from Cyan’s side too.

The [offline gallery](gallery.json) includes 144 matched pairs and 40 enlarged pairs in WebGL and Canvas. All 40 shutter comparisons gave the same rival mask as temporarily omitting the north leaf. The other 80 timed comparisons at the receiver keep their original masks. The comparison runs locally without a game server.

## Remaining sightlines

A visible edge and a clear reticle are separate tests. The downpipe, southern leaf and four painted stripes still cross the mathematical centre line at 97. See `shotProfiles.otherFacesAt97` in the [native report](rebate-navigation.json). Do not infer a fully visible body from the first coloured pixels.

The next issue is the harbour receiver. Select Cyan 1 / Amber 6 at 563. The collision box interrupts the shot for 28.06 mm, while the sloped casing leaves the rival visible. Check the west corner at 561–565 and keep both 560 and 566 clear. The opposite edge opens for Cyan 6 / Amber 3 at 549 with only 0.84 mm to spare. [Follow-up work](../../../../tasks/engineering/city-exploration.md#next-in-line) keeps those cases separate.

## Movement and cover

[Bot and shot checks](rebate-navigation.json) retained 32,007 positions and the opening times of every pair across both objectives. There are 106 split assignments and 108 interruptions. Receiver 84 blocks 8,337 of 68,013 samples in each moving and held trial. All 92,160 moving sight tests agree. Each of 16 bot starts completed the eight-leg water circuit with one plan per leg. The market circuits cover 256 protected starts, 224 returns within 2 mm, 40 crossings, 20 cover visits and 35 patrol legs per team.

The [motion checks](motion/rebate-sight.json) compare 20,718 player views, including both assignments and both cameras at 92–102. The new shutter revealed 206 more body pixels across 24 improved views, including 12 first glimpses. No previously visible player or body pixel disappeared. Restoring the old shutter and switching back reproduced all 843 changed readings. All 192 walks and 12,260 sampled player floor readings agree. Of 42,844 grid probes, 20 at x = 7.3 and z = 5.1–7.0 now read the granite below the old oak edge. They are 5 cm from the wall, inside the player’s 45 cm clearance. All three changed horizontal contact polygons lie inside the wall clearance. The remaining 1,554 polygons and walk surfaces match.

Four local 90-second rooms per build supplied the following live samples. Hit totals vary by match.

| Build | States | Active bots | Bot impacts | Host impacts |
| --- | ---: | ---: | ---: | ---: |
| Tidemark | 2106 | 12 | 56 | 9 |
| Rebate | 2188 | 12 | 58 | 13 |

## Across the game

[All 24 arenas](crossings.json) retain their [routes](routes.json), [opening balance](balance.json) and [navigation](nav.json). The ten race suites retained 3,456 results including [Spindle Quay](relay-races.json). [286 paths](paths.json) match over 196,788 camera frames. [All 22 walks](walks.json) retain their 76 stops and 9,002 frames. [Keyboard](tour-1120.json) and [touch](tour-320.json) each cover 72 stops and their detours.

The [water delivery](story/tidemark.json) still works from both ramp faces. The [walk](walk/walk.json), [portrait layout](walk/portrait/walk.json), [journal](journal/receipt.json), [sail patches](panels/sail-patches.json) and [crane sling](panels/crane-sling.json) retain progress and return views. The [sound check](audio.json) includes the waiting room, independent saved preferences and the silent defaults for ambience and footsteps.

## Rendering cost

The [same five views](views.json) total 491 submissions, 1,136 ranges and 1,265,733 vertices in both builds. [Lighting](lighting.json), [static rendering](static.json) and [fallback](fallback.json) cover all 24 maps.

The [High replay](art-replay.json) reuses the [16-seat recording](cape-town.json.gz) and [capture receipt](../tidemark/art-replay.json). All IDs and masks in the sampled replay matched. Its 12 frames did not capture the first edge shown above. Whole-frame p95 was 1.75, 1.75, 1.65 ms for Tidemark and 2.55, 1.85, 2.0 ms for Rebate. Taking the median at each of 131 timestamps across three repeats gave 1.6 ms p95 for both. The [multi-draw check](performance.json) covers all three quality levels.

The separate inspection uses the street, hall, both door edges and both player cameras at two magnifications. Each row contains 288 samples per build, including a one-pixel readback. Columns stay in release order.

| Run | Tidemark median / p95 (ms) | Rebate median / p95 (ms) |
| --- | ---: | ---: |
| [First](inspection-first.json) | 4.9 / 10 | 4.9 / 9.6 |
| [Repeat](inspection-quiet.json) | 4.4 / 7 | 4.5 / 7.4 |
| [Order reversed](inspection-reverse.json) | 5.05 / 13 | 5.0 / 13 |
| [Later repeat](inspection-late-quiet.json) | 4.6 / 7.8 | 4.8 / 7.7 |
| [Later reversed](inspection-late-reverse.json) | 6.0 / 8.9 | 6.05 / 9 |

Concurrent tests affected the timing spread. These are desktop results. Touch was emulated. Physical phones, human recognition time and network latency remain unmeasured.
