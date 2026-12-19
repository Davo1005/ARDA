# Tidemark · Spindle Quay

[Compare the harbour](index.html) · [Try the story](index.html#route) · [Check the first shot](index.html#sight) · [Reproduce the checks](../../../../context/TECHNICAL.md#tidemark-checks)

The sailmakers hide drinking water under two canvas sails. A machine scans the boat on the yellow wall. Three blue jars sit below the white stripe. At the other end of the quay, a neighbour holds out a bowl under three falling drops.

![The market from the timber ramp, before and after](art/webgl-pour.jpg)

## Follow the cargo

Open Spindle Quay and choose **Explore world → Pass the scan**. Choose **Sails → Canvas → Boat → Three**. On the north side, face the crane and take **Right**. On the south side, face the painted boat and take **Left**. Both lead west. Choose **Water** to complete the delivery, **Route** to try the other path or **Again** to restart. **Return to start** restores your camera and zoom.

![The skiff, sails and scanner](art/webgl-skiff.jpg)

[All 32 choices](story/tidemark.json) were exercised through 61 visits on each of a 320 × 568 touch viewport and an 1120 × 790 keyboard viewport. That includes the radio, wrong answers, both directions, backtracking and replay. The [harbour walk](walk/walk.json) still reaches the market ramp, stitched sail and quay landing. Leaving through the journal and returning preserves the loft position. The [sail patches](panels/sail-patches.json) and [crane sling](panels/crane-sling.json) still work as detours.

## Beyond the crane

The old quay ended in a strip of empty background beneath the sheds and crane. Water now extends past the visible shore. The opposite quay has a concrete footing, fenders and metal caps. The basin adds 408 faces outside the playable area. The four painted surfaces add 300. Both meshes are decorative. The playable floor, doors, cover and weapon rules are unchanged.

![Waterline beneath the sheds and gantry](art/webgl-basin.jpg)

[Photographs and frame measurements](art/tidemark.json) cover 21 direct views and 52 timed views in each of WebGL and Canvas. Both passed all 92 cue checks per renderer. The sacks and south market are control views outside the additions. The [offline gallery test](gallery.json) opened every comparison and all 32 game stills at both widths.

## Cover and visibility

[Native checks](water-navigation.json) matched all 32,007 positions across 128 assignments. Every one of the 64 pairs first sees the other player on the same tick when objectives swap. Of the 106 split assignments, C5/A7 alone has three windows in both directions. Holding at the target preserves all windows. The receiver blocks 8,337 of 68,013 samples both moving and held.

| Pair | Observation | Follow-up |
| --- | --- | --- |
| C5 / A5 | The first centre shot clears at tick 97. Amber still sees zero Cyan pixels in the 640-column aimed view. | The [north door control](motion/door-proof.json) recovers 12 pixels at 97 and 16 at 98 when the northern trim is omitted. The original has 0 and 5. Test a shallower door with the original collision. |
| C1 / A6 | The shot hits block 84 on ticks 561–565, clipping the west corner by 16.61 mm at 563. | Part of the rival remains visible beside the sloped housing in both builds. Check the shoulder against its rectangular collision. |
| C6 / A3 | The first clear shot at 549 passes the east edge by 0.84 mm. | Preserve this opening while reviewing the opposite corner. |

The [motion tests](motion/tidemark-sight.json) cover 192 walks, 12,260 floor checks, 42,844 ground samples and 20,718 paired actor comparisons. No silhouette or actor was lost. Disabling and restoring the two meshes accounted for all 14,110 colour differences. The [74 paired views](motion/photos/) document the change. Neither inherited edge discrepancy above was introduced or corrected here.

Bots completed the water circuit from all 16 seats. Each of 128 legs needed one plan. The separate four circuits retained 256 protected matchups, 224 doorway returns within 2 mm, 40 crossings and 35 patrol legs per team. Four local rooms per build supplied the live samples below. Match outcomes vary.

| Build | States | Active bots | Bot impacts | Host impacts |
| --- | ---: | ---: | ---: | ---: |
| Archlight | 2568 | 12 | 60 | 13 |
| Tidemark | 2314 | 12 | 51 | 23 |

## Cross-map checks

Only Spindle Quay changed map revision. [All 24 maps](crossings.json) retained [routes](routes.json), [balance](balance.json) and [bot navigation](nav.json). The ten opening suites produced 3,456 matching races, including [Spindle Quay](relay-races.json). [286 paths](paths.json) matched over 196,788 frames. [22 walks](walks.json) matched across 76 stops and 9,002 camera frames.

[All story checks](story-checks.json) cover 22 maps, with two scripts for Breakwater. [Desktop](tour-1120.json) and [touch](tour-320.json) tours each checked 72 stops plus detours. [Journal filters and progress](journal/receipt.json) passed at three widths. [Ambient sound and footsteps](audio.json) start off and respect saved choices.

## Rendering cost

Across [five fixed camera views](views.json), the submission count stayed at 491. Ranges went from 1,095 to 1,136 and submitted vertices from 1,181,061 to 1,265,733. The [lighting](lighting.json), [static](static.json) and [fallback](fallback.json) checks include all 24 maps.

The [High replay](art-replay.json) used the same [16-seat recording](cape-town.json.gz) at 800 × 450. Whole-frame p95 over 131 frames per round was 2.3, 2.4, 2.25 ms for Archlight and 1.9, 1.7, 2.3 ms for Tidemark. Of 4,320,000 sampled pixels, 427 previously empty background pixels became covered in frame 90. A separate render without the basin restored the original coverage exactly. No background was lost and the actor masks and identities matched. A [second replay](performance.json) checked multi-draw on three settings.

The market wall, boat, both seams, crane and basin were inspected at two magnifications. Each row includes 288 measurements per build with a one-pixel readback. Columns stay in release order.

| Run | Archlight median / p95 (ms) | Tidemark median / p95 (ms) |
| --- | ---: | ---: |
| [First](inspection-first.json) | 3.2 / 5.8 | 3.6 / 6.7 |
| [Repeat](inspection-quiet.json) | 3.0 / 5.6 | 3.4 / 5.8 |
| [Order reversed](inspection-reverse.json) | 3.1 / 5.8 | 3.65 / 6 |
| [Later repeat](inspection-late-quiet.json) | 2.8 / 7.6 | 3.45 / 6.4 |
| [Later reversed](inspection-late-reverse.json) | 2.6 / 5.9 | 2.9 / 6.9 |

The extra water increases the amount of geometry in view. These desktop timings include scheduling delays while other checks ran. They do not establish a sustained frame rate on a physical handset. Touch was emulated and human matches over the network remain untested.

[Next tasks](../../../../tasks/engineering/city-exploration.md#next-in-line) start at the north door. For Coil Market, use the [opening pairs](coil-seed.json), [return routes](coil-return.json) and [moving sight](coil-sight.json) from these same builds.
