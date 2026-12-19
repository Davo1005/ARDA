# Saffron Tideworks · Telltale

[Comparison album](index.html) · [Cyan 7 before](before-cyan7.jpg) and [after](after-cyan7.jpg) · [Amber 6 before](before-amber6.jpg) and [after](after-amber6.jpg)

At the edge of the ramp, the clinic crew pulled a [red stop lever](webgl-dial-1.jpg). The double ivory stripe below the needle matches the supply case. A [blue reader](webgl-reader-1.jpg) watches the ramp from the other side. A [brass pointer](webgl-float-1.jpg) on each end shows the water level. The 0.53 × 0.80 × 1.85 m enclosure has a matching solid block on the server.

Open [Saffron Tideworks](http://127.0.0.1:5081/?world=saffron-tideworks) and skip the film. Choose **Explore world → Visit front line → Crew mark → Open latch → 2×**. Use **Clinic case** to go back. At the far end, use **Visit crossing → Visit machine → Machine log → Missing vane** and return with **Hoist hold**. Compare the [phone](open-latch-320.jpg) and [desktop](missing-vane-1120.jpg) views. The offline album needs the files in this folder.

## Why the opening depended on the character

In [Windbreak](../windbreak/README.md) at `bc41a53`, the line between standing cyan 7 and amber 6 passed a ramp edge [1.221 m above the ground](../windbreak/saffron-centre.json). Two Fitters at 1.21 m were protected. Two Wayfinders at 1.25 m could hit each other. The new equipment sits beside the slope. The original ramp, spawn positions, character heights, movement and damage rules remain in place.

| Occupied-room test | Windbreak | Telltale |
|---|---:|---:|
| Standing model pairings that hit in each direction | 8 of 9 | 0 of 9 |
| Damaging shots across all 72 focal trials | 16 | 0 |
| Damaging shots across 26,112 uniform-roster trials | 416 | 360 |
| Shots hitting another occupant in these trials | 0 | 0 |
| Occupied views with any visible opponent at 360 × 204, per tier | 94 | 88 |

[Actual damage](damage.json) covers both directions, nine shooter and target combinations and four stance combinations at the affected seats. The wider sweep covers three models separately, 128 opposing directions, four stances and 17 aim offsets. No new damaging sample appeared. There are still vulnerable angles away from centre. [The depth masks](edges.json) lost 73 opponent pixels per tier and gained none. Both affected seats are concealed in all four posture combinations.

## Movement and cover

- [Twenty-seven alternatives](positions.json) screened the same lane, but each disturbed at least five deck paths. With the selected gauge all [128 deck arrival times](saffron-races.json) held. Cyan arrived first 60 times, amber 68 times. Median time to deck was 8.05 seconds. First contact came later in two races, by 24 and 44 ticks. Median first contact stayed at 2.142 seconds.
- [Moving sight](sight.json) covered 92,160 samples over six seconds. The gauge screened 334 and exposed zero. No sampled positions moved.
- Compare the [original](earlier-return.json) and [current](saffron-return.json) circuits. The 128 door visits, 96 shelter approaches and eight scenic walks retained their timings. Each team and stance still passes the original 44 sight checks and six new ones through and beside the gauge. All 82 bot goals were reached. On both teams the route from the east quay to the western pans took 1,223 ticks, down from 1,375. [The route comparison](path.json) shows a change from the ground path to the existing footbridge. The two plans have the same navigation cost and remain valid on both meshes. The new route is 0.39 m longer but has 31 turns instead of 41. Both walkers stay grounded and clear of the walls.
- [Four rooms on each release](saffron-rooms.json) covered two classic and two gun-game samples lasting 90 seconds. Every sample recorded device users and bot impacts. [The previous samples](saffron-earlier.json) used independent clocks.

## Rendering and performance

The [gauge review](telltale.json) includes 72 photo pairs, 216 feature checks and 48 gauge checks across two zooms, three tiers and both WebGL and Canvas. All 108 actor controls match the old scene with the new solid box. [Twenty fixed views](views.json) add 15,600 submitted vertices in Saffron, with draw calls unchanged at 341. The [Kestrel trim](windbreak-cost.json) saves 576 submitted vertices by omitting the underside of one rail on each plate. All [68 Kestrel photo pairs](windbreak.json) match.

The [recorded walk](saffron-tideworks.json.gz) spans 55.79 m with one host and 15 bots at 800 × 450. The [WebGL replay](performance.json) compares multi-draw on and off in Telltale. Pixels, actor masks and identities match. With multi-draw on, 95th percentile frame times were 1.6, 1.6 and 1.7 ms on High, Balanced and Low on Intel UHD 770. These measurements cover the local replay. [Canvas trials](telltale-repeat.json) compare Windbreak and Telltale.

## All 24 maps

Shared assets changed all map revision IDs. Only Saffron gained cover. [286 walks](paths.json) matched over 196,788 frames. Checks cover [136 shelter blocks and the ramp bypasses](routes.json), [both teams](crossings.json), [phone](tour-320.json) and [desktop](tour-1120.json) controls, [lighting](lighting.json), [static rendering](static.json), [fallback](fallback.json) and [audio](audio.json). Background and footsteps default to silent and retain the player’s settings. Navigation checks recorded 2,368 trips in 31 rooms. The [relay](relay-races.json), [dispatch](dispatch-races.json), [signal](signal-races.json) and [other opening races](races.json) retain their earlier results.

The [24-map Wayfinder survey](survey.json) fired 208,896 shots per release. The original centre count included only the intended opponent. The [occupied-room recheck](../lockplate/rosevault.json) found zero hits on the intended opponent and eight hits on amber 3 in Rosevault when cyan 1 or 5 aimed at amber 7. Only Saffron changed, removing 20 damaging samples. [Switchyard](switchyard.json) has the most offset exposure, with 16 directions. In a denser 55,808-shot test, both editions recorded 2,232 damaging shots including 24 interceptions. Seats 4 and 5 can hit their opposite numbers just 1 cm outside the corner.

[Reproduction commands](../../../../context/TECHNICAL.md#telltale-checks) · [Next assignments](../../../../tasks/engineering/city-exploration.md#next-in-line)
