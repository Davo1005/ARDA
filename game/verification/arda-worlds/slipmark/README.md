# Slipmark · Kiln Arcade

[Open the comparison offline](index.html) after checkout. Use **Before** and **After** or move the divider. Choose either renderer and either side of each door. The [story preview](index.html#story) lets you try the readers with captures from the game. In a running local copy, open [Kiln Arcade](http://127.0.0.1:5081/?world=kiln-arcade), skip the trailer and choose **Explore world → Pass the splint**.

The AI has stopped a delivery to the clinic. The night shift paints the answers on the blue tiles. Look for a clay bowl, a flame and a splint with two straps. A red cross offers another look at the same tile. Three green seals send the splint to the casting trolley. Follow the signal to finish. **Return to start** restores the original camera and zoom.

## What changed

A decorative mesh adds 432 faces to the three doors. The gold diamonds count the gates. Lower arrows point towards the opening. The matching red readers sit clear of the opening. The blink, check, cross and lit seals appear only on this Explore path. [Reader captures](lights/lights.json) check both zoom levels in WebGL and Canvas, including immediate replies with reduced motion and a clean exit. [Keyboard and touch trials](story/slipmark.json) include all three wrong answers, retries, a restart, replay, manual zoom and the existing route. The [trolley](fixtures/kiln.json) and shift signal remain accessible.

## Where the shot goes

The [native comparison](comparison.json) matched 39,569 movement samples across 32 paths. Of the 128 starting assignments, 32 have separate windows of contact, three have a one-tick opening and 13 first see a clear shot after a runner reaches the deck. Both [patrols and returns](after-kiln-returns.json) match Icewire. Each patrol has 41 legs. The 32 standing and crouching trips contain 160 door traversals.

| Run | What to inspect |
|---|---|
| Cyan 8 to A, Amber 5 to B | At 171 the north jamb blocks the centre by 15.4 mm. At 172 the south jamb clears by 15.1 mm. At 173 it blocks by 16.2 mm. The line returns at 559. |
| Cyan 8 to B, Amber 5 to A | Contact spans 152–170 and resumes at 601. |
| Cyan 4 to B, Amber 3 to A | Contact spans 207–229 and resumes at 580. |
| Cyan 7 to A, Amber 7 to B | First entry at 460, first contact at 678 and second entry at 1270. |

[44 paired photographs](art/slipmark.json) cover six gate approaches and sixteen moving views in two renderers. Eight pairs at tick 559 look along the outer wall and remain unchanged. The [motion report](motion/slipmark-sight.json) covers selected intervals near changes in visibility and 48 native door trips. Across 22,416 comparisons it found 6,865 clear, 6,795 covered, 6,608 partial and 2,148 out-of-frame views. All body masks matched and no visible player vanished. Hiding the decoration accounted for 974 colour differences. On-body colour counts changed in 150 local doorway samples by −5 to +9 pixels. All 11,808 ground material and height checks matched. A visible sleeve alone does not establish a clear torso line.

[Four rooms](kiln-rooms.json) recorded 1,412 playing snapshots. Twelve bots moved at least 37.497 m each and used devices. The trials recorded 56 bot-to-bot impacts and zero on the stationary host. [92,160 sight samples](sight.json) retained their results across the two builds.

## Across the game

Only Kiln Arcade changed revision. [All 24 maps](index.html#worlds) retain the first-contact and arrival tables across 3,072 distinct assignments. Overlapping suites ran 3,456 comparisons. The [286 camera paths](paths.json) match over 196,788 frames. [Twenty walks](walks.json) match over 8,338 frames and 68 stops. The eleven earlier story maps still pass. Both [desktop](tour-1120.json) and [portrait](tour-320.json) checks revisit cover and return to the route. All [cover cameras](retained/cover.json) retain their poses. All four Kiln panels match their solid blocks. The [sound check](audio.json) covers a silent start, saved preferences, user mute, footsteps and the waiting room.

## Performance and limits

Each pass sampled 288 frames per build from both directions at three doors and two zoom levels. Values below include WebGL finish and a one-pixel readback. The last pass loaded Slipmark first.

| Run | Icewire median / p95 in ms | Slipmark median / p95 in ms |
|---|---|---|
| [First](inspection-first.json) | 3.60 / 7.1 | 3.80 / 7.2 |
| [Repeat](inspection-quiet.json) | 4.15 / 7.1 | 4.40 / 7.0 |
| [Reversed](inspection-reverse.json) | 3.30 / 5.3 | 3.45 / 5.9 |

Medians rose by 0.15–0.25 ms on this machine. Other local checks were running during measurement. The [16-seat replay](performance.json) compares single and multi-draw on Slipmark using one 144-frame [recording](kiln-arcade.json.gz). The fixed-view audit matched pixels, camera and frustum candidate counts. Each quality tier sampled 32 frames, including three with visible actor pixels and thirteen with occluded actor pixels. The recording and browser measurements do not establish frame rates on a physical phone. Touch checks used Chrome emulation. Internet play and real handset latency remain untested.

[Reproduction commands](../../../../context/TECHNICAL.md#slipmark-checks) · [Next corner in Ink Junction](ink-seed.json)
