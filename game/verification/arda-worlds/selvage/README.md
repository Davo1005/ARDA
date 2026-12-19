# Selvage · Dyer’s Cut

[Open the comparison album](index.html) from a checkout. Drag the divider to compare Newsprint and Selvage across 42 views, then switch between WebGL and Canvas. The [woven heron](index.html#2) carries a single drop. Three stitches beneath its feet count the [water jars](index.html#5) on the alley side. The [terrace reader](index.html#4) registers two. Its third copper lead has been cut.

[Street before](before-street.jpg) · [Street after](after-street.jpg) · [Hidden jars on a phone](hidden-jars-320.jpg) · [Census lens on desktop](census-lens-1120.jpg)

## Why the shots stopped

The original stair and ramp carried the players but let shots pass through the masonry. Amber 7 could hit Cyan 3 and Cyan 7 even in duels. Amber 5 could also hit Cyan 5. The targets contributed zero visible pixels at both 360 and 800 px. The [occlusion controls](recipient-controls.json) separately remove terrace sections, the thread hall, the cloth screen and other players. Removing the cloth alone did not uncover those targets.

[Before](before.jpg) · [After](after.jpg) · [Geometry isolation](after-occlusion.jpg) · [Occupied A7 to C3](after-a7-to-c3-occupied--216.jpg) · [Duel A7 to C7](after-a7-to-c7-duel--216.jpg)

The production map marks exactly three existing surfaces with `blocksPulse`. The room and bot visibility tests intersect the original slopes and landing at the height of the shot. A ray above the crest stays clear. Other legacy walk surfaces retain their previous behaviour, including open spaces below upper floors. The [three street guards](placement.json) stayed out because they changed four deck approaches and exposed 404 moving samples.

The [rollback test](flag-rollback.json) switches the three flags off on the same release and replays 55,808 shots. It recovers every hit, victim, damage amount and miss from Newsprint. The [earlier pilot](flag-pilot.json) is a separate pre-art trial.

## Checks on the release

The reference is Newsprint at `a95e2c81`. All 24 revisions change with the shared renderer. Dyer’s Cut is the only map with changed collision data.

| Evidence | Result |
|---|---|
| [Dense occupied rooms](damage.json) | 124,696 shots per build across four fixtures. Each uniform roster falls from 1,012 to 712 hits. The mixed models fall from 2,700 to zero on the three affected lines, and isolated duels from 300 to zero. |
| [Target masks](edges.json) and [all starts](all-seats.json) | Per uniform roster 132 hits disappear on A7 to C3, 132 on A7 to C7 and 36 on A5 to C5. Every remaining hit retains its recipient and visible pixels at both widths on all three detail settings. |
| [24-map survey](survey.json) | In the coarser 17-angle grid of 208,896 shots per edition, 44 hits disappear. All other sectors match. Eight centre shots still reach an intervening opponent at Rosevault. |
| [Moving sight](sight.json) | Of 92,160 samples, the terrace screens 412 and exposes zero. All positions match. |
| [Original walks](earlier-return.json) and [release walks](dyer-return.json) | Four team and stance circuits, 32 door returns and two 43-leg bot patrols match exactly. The [286 archived walks](paths.json) match across 196,788 frames. Both side paths remain open. |
| [First contact](canopy-races.json) | Across 128 races, Cyan entered first 63 times and Amber 65. The median first contact moved from 10.500 to 10.917 seconds. Median deck arrival held at 13.367 seconds. |
| [Earlier rooms](dyer-earlier.json) and [new rooms](dyer-rooms.json) | Two 90-second samples per mode. Every new sample saw two or three bots use devices and two to five bot impacts. The earlier samples had one impact each. Counts vary with scheduling. |
| [Art](selvage.json) | 84 paired pictures and 252 feature views across both renderers. Another 60 tests count the drop, stitches and machine lamps at two magnifications. All 108 actor masks agree with the original shelter outlines. |
| [Travel](crossings.json) and [audio](audio.json) | The [320 px](tour-320.json) and [1120 px](tour-1120.json) tours cover all sectors. Ambience and footsteps start disabled and keep their separate saved choices. |

## Rendering

Across [20 fixed views](views.json) the sector submitted 707,988 vertices and 830 ranges in 479 draws. This is 672 fewer vertices and 12 more ranges at the same draw count. These totals depend on the camera positions.

[WebGL replay](performance.json) compares both submission paths on the same 144-frame [recording](marrakesh.json.gz) with one host and 15 bots. Actor IDs, depth and frame pixels matched. With multi-draw enabled, the high-detail runs measured p95 frame times of 2.09 and 2.84 ms on this machine.

[Ink Junction profiling](ink-cost.json) attributed 381.7 ms of a past 425.1 ms sample to the QA pixel read. In a separate six-pair cold test, direct RGB and normal writes reduced median first draw from 356.4 to 313.0 ms. The isolated change produced the same packed geometry across 24 sectors. The striped delivery reader shares 60 corner positions instead of 232 and submits the same 116 triangles. [Canvas checks](selvage-repeat.json) still see occasional slow readbacks on both editions. One 452.6 ms sample included 38 ms rendering and 414.6 ms reading back a pixel. These tests do not establish a steady gameplay rate.

## Follow-up

- [Salt Archive](next.json) has eight C8 to A8 and four C5 to A8 hits without visible target pixels. Measured at the near face, the +450 mm chords clear the east edges by 80.098 and 33.852 mm. [Trial extensions of 81 and 34 mm](salt.json) kept 32 deck approaches and removed the 12 hidden cases plus 16 other coarse samples. Review the other losses, painted masks, moving sight and both patrols before changing the live screen.
- [Breakwater](breakwater.json) retained the signed routes with the 35 mm corner and a 23 mm fin at z = −3. A visible fitting, clearances and both screen sizes still need review before release.
- Ink Junction retains the 23 previously measured 360 px silhouette gaps. The 800 px controls are visible.

[Reproduce the release checks](../../../../context/TECHNICAL.md#selvage-checks) · [Next work](../../../../tasks/engineering/city-exploration.md#next-in-line) · [Previous release](../newsprint/README.md)
