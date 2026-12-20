# Quillbend · Follow the feather

[Open the comparison offline](index.html) · [Try Book walk locally](http://127.0.0.1:5081/?world=melbourne) · [Read the other-computer handoff](../../../../context/START-HERE.md)

[![A white quill points west toward the exchange](views/after/approach-s-1x.webp)](views/before/approach-s-1x.webp)

## Finding the exchange

Choose **Skip trailer → Explore world → Book walk**. Follow the guide to the bookbinder’s workroom. Turn back through the kitchen and keep moving east until the arrow swings south. The white quill points right toward the tram lane. On the way home the gold quill points left to the workshop. The couriers painted over the eye on the AI relay’s stamp.

In the [local viewer](index.html), **Համադրել** splits each pair. Drag the seam or move it with the arrow keys. Use **Կքանստած** for the crouched angle. At the exact turn, look at 1×. The standing 2× camera crops out the ground cue. Views 3 and 4 start farther back so the cue fits at 2×. The [52 pairs](views/README.md) also cover the trim, the cabinet, the shelves, the tram and the signal. [Desktop and touch checks](viewer.json) opened all 104 photos without a server.

## Reading the traces

**Դիտել** plays the original and current paths at quarter speed, with north up. The thin dashed edge accounts for player radius. Each dot follows sampled positions from the same X −14.045, Z 20.20 until the new guide points west. The orange trace stops at the end rail. The mint trace continues one tick east before turning. The 55 columns use identical original starts on both sides. Switch between 30 and 60 Hz or scrub to the first tick.

- [The guide and camera](routes/README.md) cleared 55 of 55 original starts and 55 of 55 shifted starts at each rate. Across 4,125 combinations of start, depth, pace and tick rate, the number of stalls fell from 414 to zero.
- [A separate check](sweep.json) starts inside each version’s west entrance semicircle on a 5 cm grid. It exercises the actual camera and a fixed directional controller across both the south and west legs. It updates the keys every frame, every 1/15 s or every 2/15 s. Each of six combinations went from 175 to 197 successful starts out of 197. These are overlapping experiments.
- The [unmodified real-time driver](routes/browser.json) completed both releases on keyboard and touch emulation. The starting tick can determine whether the old route stalls. [Both live ports](book.json) completed all three stops after the switch.

## What still matches

[Checks across all 24 maps](checks/README.md) cover 384 team starts, 150 cover locations, 2,368 visits, 3,072 opening races and 22 walks. New players start with background and steps off. The tests restored saved sound choices. Match geometry and shot results matched. The pavement layer overlaps the lowest five pixel rows of some shoe soles in the 480 × 270 test. All 3,576 visible or hidden states agreed. See the [contact samples](checks/soles.png).

[The original tours](story.json) kept 66 poster visits, 136 press visits and three exact captures of the live canvas. The new paint is visible at the far right of those postcards. The measured changes begin beyond 90% of the image width. [Both local servers](live.json) saved a Sunbird print. The [atlas](atlas.json) records the new revision. Its three published images and the other 23 map revisions match Imprint.

## Render cost

[Chrome WebGL measurements](cost.json) use 800 × 450 at the two turns, the tram lane, the kitchen and the deck. Each view alternates builds across matched six-frame blocks with the same small camera sweep. Each tier contains 480 frames per build, split across standing 1× and crouched 2×. Values include a synchronous pixel readback.

| Detail | Median before → after, ms | P95 before → after, ms | Median of paired block deltas, ms |
| --- | ---: | ---: | ---: |
| High | 6.2 → 6.4 | 8.6 → 8.8 | +0.125 |
| Balanced | 6.3 → 6.4 | 8.5 → 8.7 | +0.150 |
| Low | 4.8 → 4.7 | 7.0 → 7.0 | +0.125 |
| All | 5.8 → 5.8 | 8.4 → 8.4 | +0.150 |

These are local renderer timings with a warmed scene. Physical phone performance and player recognition are untested. The separate [Coalclay probe](routes/allocations.json) measured temporary allocations on the previous server for the next navigation change.

[Repeat the checks](../../../../context/TECHNICAL.md#quillbend-checks) · [Published files and revisions](release.json) · [Next tasks](../../../../tasks/engineering/city-exploration.md#next-in-line)
