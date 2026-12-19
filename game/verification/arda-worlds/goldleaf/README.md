# Goldleaf · Glaze Circuit

[Compare five details and all 24 crossings](index.html) · [Inspect the first hit](step.html#sight) · [Reproduction commands](../../../../context/TECHNICAL.md#goldleaf-checks)

In **Explore world**, choose **Mend the bowl**. Look beside the red X on the sorter. One leaf is missing from a cracked bowl. Two silver fingers hold it above the belt. Bring back the leaf and gold lacquer in either order. A small bowl beside the clue tracks both finds.

| First choice | Second choice | Continue |
| --- | --- | --- |
| [Take shard](story/goldleaf-1120-shard.jpg) | [Find gold](story/goldleaf-1120-supplies.jpg) | [Check stamp](story/goldleaf-1120-stamp.jpg) |
| [Find gold](story/goldleaf-1120-paint.jpg) | [Take shard](story/goldleaf-1120-pieces.jpg) | [Check stamp](story/goldleaf-320-stamp.jpg) |

Fit the two leaves to match the kiln mark and sow seeds. Switch between [Before](story/goldleaf-1120-before.jpg) and [After](story/goldleaf-1120-grow.jpg). **Return to start** restores the camera and zoom. The [four-stop Kiln walk](walk/walk.json) and [portrait version](walk/portrait/walk.json) keep their own checkpoints.

## Who took the shot?

**Cyan 1 can hit a concealed Amber 2 while aiming at Amber 6.** This happens on both builds and both mark assignments. In the [replay](step.html#sight), select C1 against A6. Compare tick 29 in a full room with a duel, then remove just A2. The replay separates the camera, the aimed player and the recipient.

| Direction | Ticks at 60 Hz | Full-room recipient | Duel recipient |
| --- | --- | --- | --- |
| C1 aiming at A6 | 29–38 | A2 | A6 |
| C1 aiming at A6 | 39–40 | A6 | A6 |
| A6 aiming at C1 | 29–40 | C1 | C1 |
| C1 and A7 | 30–34 | Each other | Each other |

At tick 29 on the smoothed 360 view, 39 natural-colour pixels of A6 are visible. A2 has zero. At tick 30 A2 still has zero on both phone settings and one on desktop. The phone first shows three pixels of A2 on tick 31. The local camera and parked players use native poses. The moving rival uses 20 Hz presentation unless native feet are selected.

### What blocks the view

[Direct shots](after-glaze-interception.json) toward stationary A2 hit the shuttle cabinet. The ray to A6 clears the neighbouring clasp and passes 0.422 m from A2’s centre, inside the existing 0.45 m horizontal hit radius. Substituting both exact server boxes for the art still hides A2. In the smoothed 360 control, removing only the clasp exposes 11 pixels and removing only the cabinet exposes 61. These are isolated [inspection controls](goldleaf-sight.json). The shipped room retains both covers and the same shot rules. The concealed hit remains possible.

### Repeatable checks

- [Native comparison](comparison.json) matched 29,394 positions, 32 approaches and 128 races. Cyan reached the deck first 66 times and Amber 59 times, with three ties. The median Cyan trip finished 0.608 s earlier.
- [First-second shots](after-glaze-contact.json) cover two assignments, both directions, a duel, a full room and all 14 individual removals at each tick. Of 7,808 accepted shots per build, 808 hit the aimed opponent, 280 transferred to A2 and 6,720 missed. The separate [hall](damage.json) and [west](west-damage.json) stationary opening sweeps recorded zero damage in 124,696 and 129,056 accepted samples respectively. They share controls and should be read separately.
- [Player and bot circuits](glaze-return.json) covered both teams in both stances, 28 directed routes each, six doors in both directions, four studio turns and two 18-leg patrols. [Four 90-second rooms](glaze-rooms.json) were observed separately in classic and gun-game modes.
- [Paired photographs](photos.json) cover both builds. All 12,972 silhouette checks matched. Four smoothed phone views of the equipment lost one natural-colour pixel on a visible actor. The [art checks](art/art-check.json) verified 72 feature views, 108 actor masks, 324 historical controls and 1,679 inherited polygons.

## Recipient visibility across maps

[The full-room audit](occupied-cases.json) compares seven compatible first-second recordings. Each row shows how often a confirmed recipient had zero natural-colour pixels. All three displays observe the same hits. The counts exclude duels and all seat-removal controls. The fixtures cover selected lanes and do not estimate the frequency of hidden hits in matches.

| Recording | Hits sampled | 360 smoothed | 360 native | 800 native |
| --- | ---: | ---: | ---: | ---: |
| [Breakwater](../watchglass/step.html#sight) | 260 | 96 | 96 | 96 |
| [Rosevault](../fourfold/fourfold-sight.json) | 484 | 88 | 88 | 88 |
| [Glaze Circuit](step.html#sight) | 68 | 4 | 4 | 2 |
| [Salt Archive](../watermark/watermark-sight.json) | 76 | 2 | 4 | 2 |
| [Dyer’s Cut](../quill/step.html#sight) | 152 | 0 | 0 | 0 |
| [Resonance](../downbeat/step.html#sight) | 380 | 0 | 0 | 0 |
| [Opal Viaduct](../splice/splice-sight.json) | 168 | 0 | 0 | 0 |

Breakwater’s C2 view of A3 accounts for 94 of its 96 samples across the two assignments. The two remaining samples are A3’s shots at hidden C1 on tick 5. The [next review](../../../../tasks/engineering/city-exploration.md#next-in-line) includes those controls.

## Performance and scope

[Twenty poses](cost.json) kept 533 multi-draw and 797 single-draw calls. Submitted vertices rose by 13,584 (+1.31%) and 14,736 (+1.16%) respectively. Each inspection pass sampled 240 frames per edition.

| Inspection | Downbeat median / p95 in ms | Goldleaf median / p95 in ms |
| --- | ---: | ---: |
| [First](inspection-first.json) | 3.5 / 8.4 | 3.4 / 6.7 |
| [Second](inspection-second.json) | 3.8 / 8.4 | 3.9 / 8.4 |
| [Third](inspection-third.json) | 3.3 / 4.9 | 3.2 / 4.9 |

The [16-seat replay](performance.json) measured Goldleaf at 800 × 450. The two p95 values in ms were 2.85 and 1.95 for High, 2.15 and 2.05 for Balanced, 2.35 and 2.15 for Low. The drawing-mode toggle compares two paths within the same build. Timings reflect one development machine under concurrent load.

[Both story paths](story/goldleaf.json) passed with keyboard and emulated touch. On 320 × 568 the first camera now has 143 px of vertical space, up from 71 in the initial layout. All steps keep at least 125 px. The [interactive replay](step-checks.json) passed at both widths with 283 linked pictures. Physical phones and live network latency remain untested.

[All 24 maps](first-arrivals.json) kept the same race outcomes. Only Glaze Circuit changed revision. [286 routes](paths.json) matched for 196,788 frames and [20 walks](walks.json) matched for 8,338 frames. The [journal](journal/receipt.json), [Resonance](downbeat-story/downbeat.json), [Dyer’s Cut](quill-story/quill.json) and [Breakwater](harbor/sand.json) were exercised separately. [Audio](audio.json) starts with background and footsteps silent and retains the player’s selections. See the [new-computer instructions](../../../../context/START-HERE.md).
