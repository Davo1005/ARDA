# Clasp · The potters’ van

[Compare 52 views offline](index.html) · [Open Coalclay locally](http://127.0.0.1:5081/?world=gyumri) · [Run the checks](../../../../context/TECHNICAL.md#clasp-checks)

[![The feather, the jars and the new copper post](views/after/south-west-s-1x.webp)](views/before/south-west-s-1x.webp)

The potters turned a discarded AI scanner into a case for fired tiles. They crossed out the glowing eye with three copper staples. A cream feather on either side repeats the mark on the rescued jar. The case rests against the windscreen. Short guards wrap the sill at both ends. The roof, lights, jars and original access to the drying rack remain in place.

## See the difference a step makes

Choose **Փորձել 2 սմ քայլը** in the local viewer. Switch between the two positions, move the comparison line, crouch or inspect the opposite side. The four close views at 2× of the original jar panels are unchanged. The last eight pairs show actual combat sightlines at 1×. The image magnifier crops the same frame.

| Standing view from the west | Sunplume | Clasp |
| --- | --- | --- |
| Z −24.75812, clear | [Before](views/before/line-open-west-s-1x.webp) | [After](views/after/line-open-west-s-1x.webp) |
| Z −24.73819, stopped | [Before](views/before/line-blocked-west-s-1x.webp) | [After](views/after/line-blocked-west-s-1x.webp) |

The opponent is partly visible in both positions. The straight path to the torso crosses a copper post in the second one. The two original unexplained stops were at the **nose** of the van. The rotation puts the grille toward negative Z. Additional tests exposed gaps at the rear, too.

- [Room tests](routes/README.md) used three models, both teams and both stances. Each release gave 80 hits and 140 stops. Previously 32 stopped shots had no matching static surface. Now all 140 meet one. The separate 21,600-segment test found no gaps on its 17,280 blocked lines and no intersections on its 4,320 open lines. These are sampled angles.
- [Visibility](views/README.md) changed in 48 photo pairs. On the moving approaches 17 previously visible actors became fully hidden in each screen configuration, all behind existing cover. All 164 hit opportunities per configuration retained visible targets. The [fine probes](checks/README.md) also preserved all 40 visible hits in each run.
- [Both teams](routes/comparison.json) completed 13,232 movement ticks without a wall contact. The existing delay near the jars can occur after successive team pings from the south. Five ordinary patrol rooms did not reach that corner. The 35 cm offset is a test control. Server routes and player movement are unchanged.
- [Regression results](checks/regression.json) cover 24 worlds, 384 starts, 150 cover positions, 2,368 bot visits, 22 guided walks and saved sound settings. [Two of 144 atlas photos](atlas.json) changed, the van and the mended jar. The historical plates and camera positions stayed fixed. All [180 inspection visits and three postcard hashes](story.json) agree with Sunplume. [Release files](release.json) and [local checks](live.json) identify the playable version.

## Desktop timing

The [four-corner test](cost.json) alternates build order in six-frame blocks. It uses the same small camera sweep at 800 × 450 at each corner, standing at 1× and crouched at 2×. It measures CPU wall time through a completed WebGL draw and one-pixel readback. Each detail setting contributed 768 frames per release.

| Setting | Median before → after (ms) | p95 before → after (ms) |
| --- | ---: | ---: |
| High | 4.9 → 5.1 | 8.1 → 8.1 |
| Balanced | 4.7 → 4.7 | 8.0 → 8.0 |
| Low | 3.8 → 3.7 | 6.4 → 6.3 |
| All 2,304 frames | 4.6 → 4.6 | 7.8 → 7.8 |

On the [separate match replay](checks/replay.json), the 131 post-warm-up timestamps gave a median of 1.0 ms in both builds. The p95 moved from 1.85 to 2.05 ms. The replay's sampled cameras missed the changed areas. Use the dedicated van results to assess the chest. The [viewer](viewer.json) was tested at 320 and 1120 CSS pixels in desktop Chrome. Physical phone performance remains unmeasured.
