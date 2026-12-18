# Thaw · Rime Ferry

The nursery crew took the lever off the seed case. Its brass gear now sits below the red latch on the automated sluice. The loose end of the green wrapping matches the strip caught in the empty clips. The ferry is still waiting. The handle tells a story and has no collision or switch action.

[Open the comparison gallery on disk](index.html) · [Hand release at 2×](webgl-release-2.jpg) · [Empty clips](webgl-clips-2.jpg) · [Both banks](both-banks-1120.jpg) · [Waiting ferry](webgl-ferry-1.jpg)

## Find the evidence

Start [Rime Ferry](http://127.0.0.1:5081/?world=stockholm) with **Skip → Explore world → Visit front line**.

- Choose **Machine log → Hand release → 2×**. The close lens drops to a crouch. Follow the wrapping to the gear. Count two shutters, one red latch, three amber bars and two funnels. Choose **Sluice lock → Back to route** to restore the view. [Touch](hand-release-320.jpg) · [Desktop](hand-release-1120.jpg) · [Saved returns](hand-release.json)
- From the start of the route choose **Visit crossing → Visit outpost → Crew mark → Both banks**. At 1× look below the plant label for the empty clips. At 2× look past the shelter towards the signal on the other bank. **Winter ferry** takes you back to the trays. [Touch](both-banks-320.jpg) · [Saved returns](ferry-banks.json)
- The receiver’s **Trace signal → Quay view** still shows the frozen gate and the actual ferry across the open water. The first diagram is painted on the receiver. [Gate](webgl-gate-1.jpg) · [Ferry](webgl-ferry-2.jpg)

The [first proposed view](../frost/ferry-views.jpg) could be reached on foot. At 2× the expand button overlapped a funnel cap on the narrow screen and the sides were cropped at 800 × 450. The final camera is at (12.10, −8.15), yaw −1.198565465. Walk from (13.507, −9.55) towards (12.10, −9.55) before turning north around the house.

## What passed

| Check | Evidence |
|---|---|
| Native movement | [Frost](rime-prior.json) and [Thaw](rime-return.json) agree apart from the server digest and map revision. Cyan and amber each walked the detour standing and crouched with zero wall contacts. Steps measured 0.9980–0.9981 m. Return error was at most 1.9 mm on this detour. |
| District | 16 starts in each stance, 224 door returns, 56 directed routes, 32 visits to sealed house fronts, 24 shore visits, 120 hardware sightlines and 76 bot legs. The pilot house route still climbs to 3.22 m. |
| Cover | [14 cameras](rime.json), two zooms and two renderers produced 56 photo pairs. Three settings gave 168 visibility checks. All 72 actor comparisons matched at the front, edge and back of the two props. The two close tray views crop the lower tool clips. The separate clips camera tests that detail at both zooms. |
| Moving players | [Rime Ferry](sight.json) and [Coalclay](coalclay-sight.json) each retained 92,160 directional samples without a change of visibility or position. The [286 stored walks](paths.json) reproduced 196,217 frames. |
| Tour | [24 sectors](crossings.json), 144 traversals, 24 crew stops, 24 machine stops and 48 additional visits. The [320 px touch](tour-320.json) and [1120 px desktop](tour-1120.json) tours passed. Each optional visit also has a separate postcard and return report. Touch used browser emulation. |
| Sound | [Background and footsteps](audio.json) default to off. Explicit settings survived reload, including the signed-in waiting room. |
| Bots | [2,368 navigation trips and 31 rooms](races.json). In 128 swapped Rime Ferry races, first deck entries stayed at 48 cyan and 80 amber. Median contact stayed at 3.400 s. All 16 starts were screened. [Earlier](rime-earlier.json) and [current](rime-rooms.json) 90-second samples each include two Classic and two Gun Game rooms. Live bot impacts vary between runs. |

## Rendering

[Twenty fixed views](views.json) added 6,720 submitted vertices on Rime Ferry with the same 530 draw calls and two fewer ranges. [Static comparisons](static.json), [lighting](lighting.json) and [software rendering](fallback.json) passed across all 24 maps. [One player and 15 bots](performance.json) replayed on Thaw with multi-draw switched off and on. Both paths matched in colour, actor IDs and depth masks. Median frame time through WebGL finish was 0.7 ms in all tiers. High p95 was 1.88 ms off and 2.09 ms on. This local replay does not measure performance on a physical phone.

On Coalclay, grouping the houses by street preserved [3,720 ordered polygons](coalclay-cost.json), [168 feature views](yard-visibility.json), all eight repaired vessels and both empty pads. Over the same 20 poses, multi-draw submitted 11,238 fewer vertices and 28 fewer ranges at equal calls. The other WebGL path saved 30,822 vertices and eleven calls. The [three software depth counts](coalclay-edge.json) matched across four alternating pairs. Median first render was 547.3 ms on Frost and 509.3 ms on Thaw. The [decoded turns](coalclay-repeat.json) still vary substantially. The geometry reduction is reproducible. The small timing sample cannot establish a stable speedup.

## Shorter routes can take longer

[Coalclay races](coalclay-races.json) still split 49 cyan, 78 amber and one tie. [All 32 solo replays](coalclay-turns.json) matched their paired arrival ticks and distances. No route had a wall contact or a stationary tick. Turns count changes of at least 15° in steering. Slow ticks cover horizontal steps below 2 cm at 60 Hz, including the start.

| Team and seat | Ticks to A / B | Turns to A / B | Slow ticks to A / B |
|---|---|---|---|
| Cyan 1 | 785 / 785 | 20 / 20 | 190 / 190 |
| Cyan 3 | 647 / 647 | 11 / 11 | 103 / 103 |
| Cyan 6 | 920 / 920 | 24 / 24 | 226 / 226 |
| Amber 1 | 666 / 653 | 15 / 13 | 145 / 127 |
| Amber 7 | 973 / 867 | 31 / 23 | 280 / 210 |

Cyan 3 walked 46.385 m to A versus 45.326 m for cyan 1 and arrived 138 ticks earlier. Fewer slow steps account for part of the difference. Inspect the repeated turns near (−12.57, −8) and (−12.41, −8.23) before attributing the gap to steering. The audit changes no movement, bot routes or spawns. [Coalclay return](coalclay-return.json) · [Turn control](coalclay-turn.json) · [Room observations](coalclay-rooms.json)

## Next investigation

[Switchyard](switchyard.jpg) accounts for four of the [nine exposed pairs in 1,536 starts](balance.json). Seats 1 and 8 on each team face down the same track at 16, 21 or 26 m. All four pairings made contact at tick zero with either assignment of the deck marks. [The eight directions](switchyard.json) matched Frost at three detail settings. [Deck entry](relay-races.json) stayed 64/64. Keep the [rail circuits](switchyard-return.json) and two ground exits as controls for the next isolated cover study.

[Run the game on another computer](../../../../context/START-HERE.md) · [Reproduce checks](../../../../context/TECHNICAL.md#thaw-checks)
