# Spindle · Frostwheel

[View the comparisons](index.html) · [Explore Frostwheel](http://127.0.0.1:5081/?world=montreal) · [Repeat the tests](../../../../context/TECHNICAL.md#spindle-checks) · [Previous release](../carbon/README.md)

The medics put a gold-spoked wheel on their chest of blankets. Workers looking for help can spot a matching wheel on the roof of the market. On the other side of the market, the AI stamping press has jammed with four empty chassis moulds still on the feed rail. Number 04 marks the closed loading bay beyond the end of the raised crossing.

## Two ways to follow the rescue

Choose **Explore world → Visit front line**. Each return restores the camera position and zoom.

| Route from the aid station | What to look for | Return |
|---|---|---|
| Crew mark → [Market stoops](market-stoops-1120.jpg) | At 1× look above the chest for the second wheel. Use 2× to see the clasp and buckles. | Market wheel |
| Visit crossing → Visit machine → Machine log → [Rescue steps](rescue-steps-1120.jpg) | Find the jammed die above the four moulds, then look across the press toward the stairs. | Press cycle |

[Market stoops](market-stoops.json) has 1 m of starting clearance and [Rescue steps](rescue-steps.json) has 2.01 m. Both permit a level step forward. On a 320 × 568 display, 1× shows the whole machine. At 2× with the clue open, the lower housing falls outside the frame. Close the clue for more space. The touch and keyboard checks also tested [entry to Explore](entry-check.json), postcards and both exits.

## Movement and visibility

- [Four circuits](frostwheel-return.json) trace the 59.29 m rescue through the market from each team, standing and crouched. They cover five rooms, eight doors, five older walks in both directions, the 1.4 m high deck and the ground bypass. Each ends within 2 mm of spawn. The view through the market doors remains clear for 18.30 m. The two standing bots completed 22 legs with one plan each.
- [Image comparisons](frostwheel.json) use the same snow, camera and clock for Carbon and Spindle. Twelve viewpoints, two zoom levels, three detail settings and two renderers give 144 feature checks. A strap originally hid one extra pixel on a standing actor. Shortening it restored all 72 WebGL depth masks. [Moving visibility](sight.json) matched all 92,160 samples.
- The market trim follows the closed window walls. Bay 04 ends 57 cm beyond the arena. No cover extents, collision surfaces or movement rules changed.

## Rendering and wider checks

[Fixed cameras](views.json) show changes on two maps. Frostwheel adds 63,144 submitted vertices and 15 draw calls over 20 multi-draw views. The [16-seat replay](performance.json) compares two drawing paths on the same release at 800 × 450. With multi-draw the local 95th percentile frame times were 2.49 ms on High, 1.60 ms on Balanced and 1.79 ms on Low. These measurements describe one machine. [Static rendering](static.json) · [Lighting](lighting.json) · [Fallback](fallback.json)

[Ink Junction](ink-cost.json) drops 66 hidden studio and mast triangles and shares 444 previously repeated vertex positions across the van, relay and clock. Over 20 views this saves 7,506 submitted vertices with multi-draw and 3,858 without it. All 144 rain images, 40 fixed frames, 144 actor masks and the baked shadow matched Carbon. [Ink Junction sight](ink-sight.json) and [route checks](ink-return.json) cover the street and tower.

[Routes](routes.json) cover 384 spawns and 132 cover entries across 24 maps. [Crossings](crossings.json) include 144 traversals. [286 recorded walks](paths.json) retain 196,022 movement frames. The [phone](tour-320.json) and [desktop](tour-1120.json) tours include 48 cover approaches each. [Audio](audio.json) starts with background and footsteps silent and restores the saved mix.

[Bot navigation](races.json) covers 2,368 trips and 31 rooms. The [second opening suite](truck-races.json) and [encounters](encounters.json) exercise additional scenarios. Human match balance remains unmeasured.
