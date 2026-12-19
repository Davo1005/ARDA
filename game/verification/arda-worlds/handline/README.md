# Handline · Cerulean Lift

[Compare before and after](index.html) · [Replay the first second](step.html#sight) · [Check eight maps](visibility.html) · [Reproduce the checks](../../../../context/TECHNICAL.md#handline-checks)

Choose **Explore world → Carry supplies**. The lift is locked. Two yellow bands mark the free end of a teal sling around the dressings. Inspect the brake and its red cleat, or carry the parcel straight to the stairs. Follow the gold tiles to the landing. At **Clinic pulleys**, use 2× to see the cross on the suspended parcel.

| Stage | What to try |
| --- | --- |
| [Aid chest](story/handline-1120-pack.jpg) | Follow **Use lift → Check drum**. The jaws hold the cable below the wheel. **Back to kit** restores the starting choice. |
| [Porters’ route](story/handline-320-steps.jpg) | Choose **Take stairs → Follow tiles → Hook sling**. The knot beside the steps matches the parcel. |
| [Handline](story/handline-1120-half.jpg) | Pull twice. The badge shows the load rising as the rope end descends. Lower it from either height to try again. |
| [Landing](story/handline-320-sent.jpg) | Hand the supplies to the porter. Start another delivery or return to the original camera and zoom. |

The pulley in the clue tracks progress. The world model is a fixed relief on the lintel. Neither the tram nor the collision geometry moves. [Both routes](story/handline.json) passed with keyboard and touch emulation, including reduced motion. At 320 × 568 the brake view grew from about 95 px to 143 px high. The [Bakery walk](walk/walk.json) keeps its own checkpoints.

## A one-tick opening

At 60 Hz the C8 line to A3 opens for tick 27, closes and reopens at 34. To A6 the corresponding ticks are 28 and 36. Both assignments agree. [Compare native hits](after-cerulean-contact.json) with the [rendered frames](handline-sight.json).

| Direction | Result in the full room |
| --- | --- |
| C8 → A6 | Parked A3 takes the hit at ticks 28 and 36–38. Removing just A3 restores all four hits to A6. At tick 39 A6 reaches the shot first. |
| A6 → C8 | A3 is on A6’s team. A3 blocks every C8 body pixel at ticks 36–39 but the shot still reaches C8. Removing A3 reveals 48, 44, 52 and 52 colour pixels in the smoothed 360 view. |

At tick 28, the smoothed phone view shows 47 pixels of A3 and 42 of A6. The lamp’s visible shaft is 0.105 m wide at that height. The physical post remains 0.44 m wide. Substituting the full box leaves 20 pixels of A3 visible. The narrow shaft and the teammate overlap are separate effects. These diagnostic substitutions never run in the game.

[Recipient controls](after-cerulean-interception.json) include the parked player. The local camera and parked players use native positions. A moving rival uses 20 Hz updates in the full-room view. Both releases share the same eight hidden samples per display, across two assignments. The [eight-map audit](occupied-cases.json) counts only shots with all seats present.

## Teams and routes

- [Native comparison](comparison.json) matched 27,519 positions on 32 approaches, both marks and 128 races. Cyan reached the deck first 63 times and Amber 65. The median Cyan arrival was 0.025 s later despite travelling roughly five metres less. Slowing near waypoints and turning accounted for the difference.
- Of 7,808 accepted shots per build, 3,344 reached the intended opponent, 112 transferred and 4,352 missed. These include duels, full rooms and each of 14 individual omissions. The [separate stationary sweep](damage.json) recorded zero damage in 137,776 shots per build.
- [Four circuits](cerulean-return.json) exercised both teams standing and crouched through 50 directed routes each, seven rooms and both 13-leg patrols. [Four 90-second rooms](cerulean-rooms.json) covered classic and gun-game modes.
- [Actor comparisons](handline-sight.json) matched in 11,178 paired observations. The [photo index](photos.json) includes 278 paired movement and control photographs and ten signed tour views.

## Read the evidence

[Visibility by shot](visibility.html) opens offline. Choose a map, display and direction, then step between hits. The striped frames have zero visible body pixels. A count of one pixel still counts as visible. Each hit is recorded on three displays. Across eight maps, the viewer checks 204 direction and display combinations and 5,412 observations. Repeated mark assignments and different sample sizes make these unsuitable as estimates of match frequency. Breakwater accounts for 96 hidden recipients among 260 selected hits per display. The next check separates cabinet edges from teammate occlusion.

The [replay controls](step-checks.json) exercised 256 route choices, 3,904 room states, 262 image selections and three post variants per viewport at 320 and 1120 pixels. All 283 linked photos loaded. The [gallery](index.html) covers 34 comparisons, nine delivery stops and 3,072 distinct mark and seat combinations across 24 maps. The source suites include 3,456 race comparisons with repeats.

[Route checks](routes.json) covered 286 routes and 196,788 frames. The [20 guided walks](walks.json) covered 8,338 frames. The five stories include Carry supplies and the four earlier stories at Glaze Circuit, Resonance, Dyer’s Cut and Breakwater. [Sound](audio.json) starts with ambient audio and footsteps off and keeps the player's choices. Physical touch devices and internet sessions remain untested.

## Art and frame time

[Artwork](art/art-check.json) covers 28 photographs, 84 material views, 72 actor comparisons, 144 older feature views and 18 paired stair walks. All 3,232 prior polygons remain. Four Canvas views initially differed after different camera histories. Repeating them from the same camera history matched all four views and twelve pigment controls. See the [older feature checks](art/existing.json). On the suspended parcel the red cross can shrink to a single WebGL pixel at 1×. It covers at least eleven at 2×.

[Twenty fixed views](cost.json) retained the same draw ranges and call counts. Multi-draw submitted 0.63% more vertices and single-draw 0.52% more.

| Inspection run · 240 frames per build | Goldleaf median / p95, ms | Handline median / p95, ms |
| --- | --- | --- |
| [First](inspection-first.json) | 8.25 / 14.5 | 8.1 / 14.9 |
| [Second](inspection-second.json) | 8.6 / 14.8 | 8.8 / 14.7 |
| [Third](inspection-third.json) | 8.2 / 15.5 | 7.9 / 15.5 |

The [16-seat replay](performance.json) compares two drawing modes within Handline at 800 × 450. Its paired p95 values were 1.95 / 2.50 ms on high, 2.00 / 1.90 on balanced and 2.50 / 2.20 on low. These are local samples taken under concurrent load.
