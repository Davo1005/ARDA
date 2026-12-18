# Lantern · Rime Ferry

[Open the comparison album](index.html) · [Visit the dock](http://127.0.0.1:5081/?world=stockholm) · [Reproduce the checks](../../../../context/TECHNICAL.md#lantern-checks) · [Previous release](../marquee/README.md)

The crew waits with two trays of seedlings. Three amber bars on the receiver show that the ferry is calling. The AI has locked both shutters. Match the gold funnels on the plate to the ship beyond the gate.

In Explore world choose **Visit front line → Visit crossing → Cover view → Trace signal → Quay view → Receiver**. Use **Back to route** at any stop to restore the original approach and zoom. Try the other ramp with **Other side**. The [touch and desktop checks](ferry-tour.json) cover both directions, 12 screenshots and eight postcards. The [album](index.html) has 30 paired photographs from Marquee and Lantern.

## What changed

- [Nursery and receiver](ferry-signal.json) · At 11 poses, two magnifications and three detail settings, the receiver is visible from the deck. The shelter still screens the nursery. The [market bend](detour-1.jpg) gives a view of both. Lowering the frost trim restored the last three lost pixels. Four outlines and all 72 actor masks now match the old scene.
- [Gate and ship](ferry-lock.json) · Both funnels and the latch were individually visible from the gate and quay across 24 WebGL and Canvas samples. The gate ends at z −32.04 m and the ship at −39.96 m. Both remain outside the playable bank.
- [Dock circuits](ferry-return.json) · From the first seat of each team, standing and crouched players walked eight raised legs, eight ground legs and the signed ticket window, porch and chart route in both directions. Maximum waypoint error was 8 mm. Both ground lines share the southern corridor. [Marquee controls](ferry-controls.json) document the blocked water edge. [Moving sight](sight.json) kept positions and visibility unchanged across 92,160 directional samples.
- [Rosevault](platform-cost.json) · Removing hidden faces saved 66 triangles. Across 20 views the renderer submitted 2,064 fewer vertices with multi-draw and 1,680 fewer without. Draw calls held steady. Multi-draw used one more range. The two-sided station sign remains in place.

## Checks across the 24 maps

The shared module change advanced every revision. Only Rime Ferry and Rosevault changed the [fixed-view counts](views.json). The ferry adds 29,016 submitted vertices and 16 draws over 20 views. [Static rendering](static.json) matched across the two drawing paths. The [16-seat replay](performance.json) compares those two paths within Lantern at 800 × 450. With multi-draw, 95th percentile frame times were 2.41 ms on High, 3.11 ms on Balanced and 2.21 ms on Low. These are local measurements. [Fallback](fallback.json) and [lighting](lighting.json) cover every map.

[Routes](routes.json) cover 384 starts and 132 cover entries. [Crossings](crossings.json) include 144 traversals across both directions and three movement modes. The [320 px](tour-320.json) and [1120 px](tour-1120.json) tours each checked 48 cover visits. The [286 route recordings](paths.json) retained 196,022 movement frames. [Audio](audio.json) started with background and footsteps silent and restored a saved mix.

[Bot navigation](races.json) covered 2,368 trips and 31 rooms. [Truck races](truck-races.json) and [encounters](encounters.json) provide additional controls. These checks do not measure competitive outcomes for human teams. [Spawn visibility](balance.json) remains at 11 of 1,536 pairs.

The next field check is the sightline from the market bend. Keep the shelter and test access from both teams before offering that stop.
