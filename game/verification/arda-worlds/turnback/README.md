# Turnback · Switchyard

19 December 2026 · [Bobbin](../bobbin/README.md) (`b08c0477`) to Turnback · [Repeat the checks](../../../../context/TECHNICAL.md#turnback-checks)

Open the [comparison album](index.html) from disk. Drag the divider or use the arrow keys. The first 32 comparisons show the reader, the approaches and two west controls in WebGL and Canvas. The remaining 24 include a reverse view for each crossing.

## The two gold leads

The scanner still watches the siding. Both stops show red. Two gold leads connect the green sockets under the eye, following the rails on the driver's board across the tracks. The new red bands wrap around each end, where the extensions face the two approaching teams.

![The sockets and leads under the machine eye](webgl-reader-1.jpg)

![The north end before and after](webgl-north-1.jpg)

The east plate extends 5 cm past each end of the gantry and 1 mm farther into the siding. The inner face remains at x = 7 m. The [camera checks](reader.json) measured 96 detail views and 18 player masks. We rendered the old plate with three extra solid strips as a reference. A recessed rim showed 46 extra standing pixels and 43 extra crouched pixels at the near corner. Tiling the end at the collision boundary matched the reference on all three settings. The foreground stayed visible and the player directly behind the gantry stayed hidden.

## What the fifth seats can see

The [occupied room](room-damage.json) accepted 143,008 shots in each build. **88 formerly damaging shots stopped at the reader.** No shot gained a recipient or struck a different player. Offsets here measure where the shot grazes the target. The sign flips on the return shot.

| Roster | Shots per build | Damaging before | Damaging after |
|---|---:|---:|---:|
| Wayfinder | 55,808 | 1,288 | 1,280 |
| Fitter | 55,808 | 1,288 | 1,280 |
| Mixed corner pairs | 31,392 | 936 | 864 |

[Both directions](switchyard-native.json) now block 360 mm in all nine model pairings and four stance combinations. The 378 and 432 mm shots still hit. The separate [focused run](switchyard-room.json) includes two ways of setting the angle. Its 144 closures overlap the main test and must be counted separately.

- [Cyan 5 looking at Amber 5](switchyard-c5-east.jpg) still has 48 damaging samples in the Wayfinder sweep. At 800 × 450 all 48 lack visible target pixels. At 360 × 204 that count is 44. The standing 432 mm view with smoothing shows 56 target pixels. The 378 mm view shows none.
- [Amber 5 looking back](switchyard-a5-east.jpg) can still see a sliver at 360 mm even though the shot stops. A visible shoulder and a clear shot along this particular angle are separate measurements.
- The [visibility report](switchyard-sight.json) compares [20,664 masks](switchyard-masks.json) over three settings and three display configurations. Some silhouettes narrowed. No previously visible recipient of a surviving hit disappeared. [Camera records](switchyard-views.json) accompany the photos. These checks use browser framebuffers. A physical phone was unavailable.

## Why the second guard stayed out

The [two-piece trial](switchyard-alternatives.json) blocked the forward line but changed both tenth patrol legs from 494 to 467 ticks. The standing reverse walk grew by 3.7 mm. Three of 12,118 additional layouts kept all 32 deck tracks. None of those three kept the tested patrol. This is a finite search.

[Bobbin](earlier-return.json) and [Turnback](switchyard-return.json) match on all 68 rail returns, four full journeys, both patrols and the opening races. Both seventh seats match standing and crouched. All 10,609 measured deck positions match. The [32 paired motions and shelter walks](cover-approaches.json) match the [old walks](earlier-sight.json). No position or sight result changed in [92,160 moving samples](sight.json). Two Classic and two Gun Game [live room observations](encounters.json) recorded device use and bot impacts. [Earlier rooms](earlier-rooms.json) provide context. Real-time room outcomes vary.

## Release checks

- The shared layout file rotates all 24 revisions. Only Switchyard’s east reader changed in the parsed layouts. [Both teams](routes.json) cleared all maps and [all starts](balance.json) passed. [286 directed walks](paths.json) matched over 196,788 frames. Ten opening suites matched across 3,456 comparisons. The [main suite](races.json) also records 2,368 bot trips.
- [Desktop](tour-1120.json) and [simulated touch](tour-320.json) each returned from 72 detours. [Audio](audio.json) stayed silent at startup and respected the player's saved choices. [Lighting](lighting.json), [static views](static.json) and [Canvas](fallback.json) passed across 24 maps.
- The reader grew from 249 to 343 triangles. At the five [fixed views](views.json), Switchyard held at 242 draw submissions. Ranges rose from 528 to 548. The other 23 maps had identical submission, range and vertex counts.
- The [16-seat replay](performance.json) toggled multi-draw on this release at 800 × 450. With it enabled, the two High runs measured 2.22 and 2.19 ms at the 95th percentile. These desktop timings compare rendering modes within one build. They do not measure a speedup over Bobbin.

The [work queue](../../../../tasks/engineering/city-exploration.md#next-in-line) carries the moving visibility checks for Rosevault and Switchyard.
