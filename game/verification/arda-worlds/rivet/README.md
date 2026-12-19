# Rivet · Three corners at gate 07

[Compare the corners offline](index.html) · [Trace a shot](index.html#trace) · [Carry the letter](../waxwing/index.html) · [Reproduce the checks](../../../../context/TECHNICAL.md#rivet-checks)

At Coil Market, look up from the low foot of locker bank 107. Someone has patched the machine’s casing with a striped plate and riveted the van’s gold V to it. A folded steel lip marks the height where two runners’ shots hit the corner. Two catches finish the northern edge.

![The locker before and after the repair, with the striped plate and the gold V](art/webgl-corner.jpg)

## Follow one shot

In the [interactive plan](index.html#trace), choose C2 and A2 and move from tick 36 to 37. Switch cameras or swap the destinations. The overhead section follows the line between their torsos at 1.21 m. The foot below ends at 0.94 m.

- At 36 the segment passes through 63.2252 mm of the locker. Both ends of that crossing now meet visible steel.
- At 37 the shot passes 8.841 mm west of the corner at the near face. Both runners can hit each other.
- At the far end, choose C6 and A3 at tick 40. Cyan clips 3.6879 mm of the northeast corner. Amber’s shot stops at 110 first. The plan extends the line to 107 for comparison.

The [geometry](geometry.json) adds one mesh with 248 vertices and 124 faces inside the existing cover. The [trace](trace.json) uses the server’s recorded positions. Collision, bot paths, damage, spawn points and the delivery sequence are unchanged.

## What the samples establish

The [native route report](rivet-navigation.json) compares Waxwing and Rivet for 128 assignments. In each of the moving and held sweeps, 7,092 of 74,297 torso segments intersected the locker. The old mesh accounted for 6,996. Of the remaining 96, the southwest repair covers 80 and the northern catches cover 16. Both ends match the cover on those 96 crossings. No clear segment acquired a hit on the new mesh. These measurements apply to the sampled positions and height. They do not establish exact agreement on every face or at every stance.

[Compare the last visible pixels](index.html#edge) against the [visibility report](motion/rivet-sight.json). Of 21,216 paired readings, 11,067 had an open shot. The rival was in frame in 10,614 and outside it in 453. No visible rival disappeared on an open shot. In 96 open readings the repair hid part of the silhouette. All 12 complete losses came from C2 at tick 34, when the shot was already blocked. At tick 37 and 640 × 360, C2 kept 96 pixels and A2 kept 45 of 46. Across 1,940 south approach segments, all 1,094 clear lines stayed clear and all 846 blocked lines now intersect visible geometry.

The [art comparisons](art/rivet.json) include equipment and shadows. The motion masks exclude shadows. The two counts measure different things. Replaying changed views with the repair hidden restored the prior silhouettes. In 35 emulated mobile readings the RGB values varied between runs. The masks and presence checks agreed. The [viewer test](gallery.json) opens 184 WebGL and Canvas pairs, 32 crops, 64 plan settings and 18 moving comparisons at both 320 and 1120 pixels. A physical phone still needs a pass.

## Routes, sound and load

- [Navigation](nav.json), [routes](routes.json) and [camera paths](paths.json) cover 24 worlds. All 3,456 paired races matched the earlier outcomes. The 286 paths reproduced 196,788 camera frames. The [walks](walks.json) retained 76 stops across 22 guides. Check the [market walk](walk/walk.json) and [journal](journal/receipt.json) separately.
- The [story comparison](tours.json) retains all 23 interactive stories. The [letter run](story/waxwing.json) exercises 26 choices. Inspect [narrow](tour-320.json) and [wide](tour-1120.json) views. The [audio check](audio.json) covers silent background and footsteps on first use and the player’s saved choices.
- The [16-player replay](art-replay.json) changes ten covered pixels at frame 103. Compare [before](replay/before-world.png), [after](replay/after-world.png) and [the same build with only the repair hidden](replay/without-rivet-world.png). The [mask record](replay/mask.json) locates them at x 414–415, y 227–234. The ordinary identical-mask test flags this difference. The separate Rivet check requires those exact changes, unchanged actor IDs and full restoration in the control pass.
- The [five inspection views](views.json) kept 761 draws. Submitted vertices rose from 2,244,201 to 2,257,257. In the replay the pooled 95th percentile fell from 5.64 to 5.54 ms while the 95th percentile across per-frame medians rose from 4.15 to 4.50 ms. Concurrent local runs limit timing comparisons. The [multi-draw comparison](performance.json) checks the same release with batching on and off.

## Next stop

Rosevault still needs its clock story. Start with the [recorded openings](before-rosevault-openings.json) and [relay corners](rosevault-relay.json). In 14 of 32 targeted samples at blocks 89 and 90, the visible edge and the existing cover disagreed. Those are baseline observations for the next pass.
