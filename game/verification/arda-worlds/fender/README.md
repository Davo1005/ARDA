# Fender · Five ticks behind steel at Spindle Quay

[Compare player views](index.html) · [Locate each impact](index.html#trace) · [Check a crouched view](index.html#channel) · [Repeat the tests](../../../../context/TECHNICAL.md#fender-checks)

**At the harbour receiver, both runners can see each other while a shot towards the torso clips cover.** The sloping casing left what looked like an open gap. A post with three yellow bands, a diagonal brace and a bolted foot now marks the west corner. The server has always stopped those shots. The post changes the view along the lane.

![The receiver at the quay](art/webgl-corner.jpg)

## Where the shot stops

In the [offline viewer](index.html#sight), select Cyan 1 and Amber 6, step from 560 to 566 and swap cameras. The [server trace](fender-navigation.json) records the line to the torso every 1/60 second. The signed distances below are horizontal clearance at the limiting corner. Negative values mean the line enters the cover. The last column measures travel inside it.

| Tick | Clearance (mm) | Travel (mm) |
| ---: | ---: | ---: |
| 560 | +11.9708 | 0.0000 |
| 561 | -4.1858 | 7.1648 |
| 562 | -13.7734 | 23.4229 |
| 563 | -16.6116 | 28.0603 |
| 564 | -12.8913 | 21.6228 |
| 565 | -2.9647 | 4.9352 |
| 566 | +13.2258 | 0.0000 |

At 563 the line previously missed the inset casing by 442.08 mm along X. The [new faces](geometry.json) meet at X 10.8, Z −2.05 and span the torso height of 1.21 m. The decoration uses existing materials, 176 vertices and 132 triangles. It leaves the other 27 meshes, 27 instances, collision blocks and floor in place.

Both assignments and both firing directions give 20 matching impacts on faces 24 and 26 and 40 control lines that miss the new guard. The opposite corner at C6/A3 tick 549 keeps 0.8353 mm of clearance. The [north shutter](../rebate/index.html#trace) at C5/A5 tick 97 keeps 8.7521 mm. All 64 control images for these two pairs retain the same rival pixels.

## What the players see

[The gallery test](gallery.json) covers 144 pairs and 56 enlargements at each width, 320 and 1120. [The colour comparison](art/fender.json) counts the screen pixels that change when the rival is hidden, including equipment and shadows. The following readings use the first assignment at 563.

| Camera | WebGL before → after | Canvas before → after |
| --- | ---: | ---: |
| [Cyan 1](art/crop-webgl-ab-c1a6-c1-aim-563.jpg) | 6,826 → 4,425 | 1,650 → 1,029 |
| [Amber 6](art/crop-webgl-ab-c1a6-a6-aim-563.jpg) | 6,462 → 4,933 | 1,570 → 1,174 |

At the open ends, 560 and 566, the rival retains at least 66.77% of those pixels in WebGL and 64.69% in Canvas. Removing the guard restores the baseline in all timed views.

[Moving and crouched views](motion/fender-sight.json) use a separate mask that omits shadows. Of 20,718 comparisons, 1,283 changed the mask and another 234 changed only colour. Removing and restoring the post isolated its effect. Among 11,700 samples with a clear shot, 474 lost part of the silhouette and none lost the whole rival.

One blocked view along the south channel lost its final 30, 12 and 20 pixels in three display modes. Cyan crouches while Amber stands behind the receiver. [Replaying without the held item](prop.json) shows that only the weapon tip was visible there. A separate two-pixel edge at tick 566 survives with or without the item at 640. The report includes 38 pairs of motion captures.

## Coverage and remaining gaps

The [route sweep](fender-navigation.json) tests each torso segment against triangles in the housing and post. The moving and held runs each include 68,013 segments. The post misses all 59,676 clear shots. Of the 8,337 stopped shots, 5,266 crossed the housing and an additional 616 now cross the post across 40 pairs and 80 assignments. Both runs still have **2,455 blocked lines missing both meshes**. The largest group crosses the south and west faces (956). Recheck C2 → A and A8 → B at ticks 399–448 first. See [the queue](../../../../tasks/engineering/city-exploration.md#next-in-line).

All 32,007 positions, 128 assignments, 106 split sight windows and 92,160 visibility samples retain the same gameplay. Checks include 256 protected starts, 224 doorway returns, 136 circuit legs, 40 crossings, 20 cover visits, 35 patrol legs per team and 128 single-plan water-route legs. All 192 native walks matched.

Four local 90-second rooms per build supplied the following live samples. Hit totals vary by match.

| Build | States | Active bots | Bot impacts | Host impacts |
| --- | ---: | ---: | ---: | ---: |
| Rebate | 2237 | 12 | 60 | 6 |
| Fender | 2174 | 12 | 57 | 15 |

## Across the game

[All 24 arenas](crossings.json) retain their [routes](routes.json), [opening balance](balance.json) and [navigation](nav.json). The ten race suites retained 3,456 results including [Spindle Quay](relay-races.json). [286 paths](paths.json) match over 196,788 camera frames. [All 22 walks](walks.json) retain their 76 stops and 9,002 frames. [Keyboard](tour-1120.json) and [touch](tour-320.json) each cover 72 stops and their detours.

The [water delivery](story/tidemark.json) still works from both ramp faces. The [walk](walk/walk.json), [portrait layout](walk/portrait/walk.json), [journal](journal/receipt.json), [sail patches](panels/sail-patches.json) and [crane sling](panels/crane-sling.json) retain progress and return views. The [sound check](audio.json) includes the waiting room, independent saved preferences and the silent defaults for ambience and footsteps.

## Rendering cost

The [five inspection views](views.json) keep 491 submissions. Ranges increase from 1,136 to 1,145 and submitted vertices from 1,265,733 to 1,270,587. [Lighting](lighting.json), [static rendering](static.json) and [fallback](fallback.json) cover all 24 maps.

The [16-seat replay](cape-town.json.gz) uses the [original capture](../tidemark/art-replay.json). On the [first run](art-replay.json) the reported High frame p95 rose from 2.04 to 2.20 ms. On a [later run](art-late.json) it fell from 1.74 to 1.60 ms. Each run contains three rounds of 131 frames. The 12 sampled images retain actor IDs, depth, uncovered actor masks and static alpha. In the colour comparison 171 world pixels and 334 static pixels changed above the three-level threshold. The [multi-draw check](performance.json) covers all three quality levels.

The following separate measurements include a one-pixel readback and 288 samples per build. They cover the receiver and both runner views at two magnifications. Columns stay in release order.

| Run | Rebate median / p95 (ms) | Fender median / p95 (ms) |
| --- | ---: | ---: |
| [First](inspection-first.json) | 3.8 / 6.4 | 3.7 / 5.9 |
| [Repeat](inspection-quiet.json) | 3.55 / 9.6 | 3.5 / 10.9 |
| [Order reversed](inspection-reverse.json) | 4.7 / 10.9 | 4.7 / 10.7 |
| [Later repeat](inspection-late-quiet.json) | 3.8 / 6 | 3.7 / 5.1 |
| [Later reversed](inspection-late-reverse.json) | 2.5 / 3.4 | 2.6 / 3.6 |

Timing varied between runs. Touch was emulated on desktop. Physical phones, human recognition time and network latency remain unmeasured.
