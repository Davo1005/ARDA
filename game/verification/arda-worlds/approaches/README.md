# Opening routes and rendering cost

[Compare the approaches](index.html) · [Previous release](../openings/README.md) · [First environment pass](../frontlines/README.md)

Open the local comparison in a browser. Choose a sector and switch between **Cover** and **Crossing**. The gallery links to all 24 pairs of approach frames. Each pair uses the same camera in both builds. The previous build is `affb551`. When the deck moved, both images use the new approach camera. The other 21 layouts are unchanged.

## Three exposed approaches

| Sector | Direct spawn pairs out of 64 | Most opponents visible from one seat | Median first sight | First on deck, Cyan / Amber / tied |
|---|---:|---:|---:|---:|
| [Tideglass Works](index.html#sluice) | 8 → 0 | 7 → 0 | 2.017 → 3.225 s | 32 / 95 / 1 → 56 / 72 / 0 |
| [Reedline Conservatory](index.html#greenhouse) | 11 → 0 | 6 → 0 | 1.717 → 3.092 s | 43 / 84 / 1 → 62 / 66 / 0 |
| [Breakwater](index.html#quay) | 20 → 4 | 5 → 2 | 1.375 → 1.783 s | 66 / 62 / 0 → 65 / 61 / 2 |

**Tideglass Works.** Two reclaimed sluice doors carry copper handwheels and graduated sight strips. The crossing shifted about 2.7 m. The median time gap narrowed from 5.250 to 1.625 s, while the distance gap on the same bot tracks grew from 1.831 to 6.376 m. Cyan still takes longer. The original gauge walk retained 2,394 movement frames through four approach and continuation paths. [Sluice doors](cover-tideglass-works.jpg) · [Crossing](crossing-07.jpg)

**Reedline Conservatory.** Two timber shutters carry the seed reserve emblem. The crossing moved along the conservatory perimeter. The median path gap dropped from 11.941 to 0.492 m. Both approaches take longer, with median arrivals of 13.100 and 12.625 s. The bird hide and its return route remain open. [Greenhouse shutters](cover-reedline-conservatory.jpg) · [Crossing](crossing-08.jpg)

**Breakwater.** Five cargo panels with rubber fenders and rescue rings screen the quay. Four starting pairs retain direct shots. The previously most exposed Amber seat can see one opponent. The crossing stays put. [Cargo panels](cover-breakwater.jpg) · [Crossing](crossing-03.jpg)

The [server race report](races.json) runs each opposing seat pair twice with teams swapped, for 384 races per build. Each character walks at 60 Hz toward its mark. Contact means a clear standing torso shot. Entry requires feet on the raised flat. Distances follow the simulated player to first entry. There is no damage in these trials. Human match outcomes remain unmeasured.

[Spawn checks](balance.json) use a separate reversible path to the deck centre. Across 1,536 opposing seat pairs, direct openings fell from 200 to 165. Both teams reached all ramps, bypasses and cover. All 384 starts contributed to 2,368 bot navigation trips. The separate bot checks cover 31 real-time rooms, 96 deck rays and 22 geometry cases. The largest goal offset was 0.328 m.

## Drawing the same scene with less work

The renderer tests small runs of triangles against the camera, then combines adjacent visible runs with matching texture and lighting inputs. It keeps the original triangle order through coplanar details and checks for tile changes after an atlas loads. Static shadows still bake from the full scene. A two-metre grid keeps floor polygons in height order for boot shadows, footsteps and surface lookups. The shader no longer carries an unused alpha discard branch.

[Static comparison](static.json) holds the final map geometry fixed while switching renderer code. Five poses per sector cover all three detail levels and a 3× High lens. All 480 RGBA comparisons at 480 × 270 were exact. All 139,152 floor material and height checks matched the earlier implementation, including seams.

| Workload across 480 views | Earlier renderer | Updated renderer |
|---|---:|---:|
| Static vertices submitted | 64,058,082 | 29,852,415 |
| Static draw calls | 15,341 | 12,764 |
| Rosevault vertices across 20 views | 6,658,770 | 3,136,398 |
| Rosevault draw calls across 20 views | 2,648 | 1,507 |

Overall submissions fell 53.4% by vertex and 16.8% by draw count. Eleven sectors issued more calls while submitting fewer vertices. Smaller batches trade CPU submission work for fewer offscreen triangles. The gallery can filter the sectors with more calls. Counts alone cannot establish a frame-rate improvement.

## A moving 16-seat match on Rosevault

[Paired measurements](performance.json) use the same 58.8 m recording of one player and 15 server bots on Intel UHD 770. The original moving High session had a 50.1 ms p95 frame interval at 800 × 450. Replay follows its recorded timestamps, excludes the first second, alternates build order and includes four rounds of 134 measured frames per build and setting. The replay timer includes WebGL synchronization and excludes network delivery and presentation.

| Detail | Median render ms, before → after | Pooled p95 render ms, before → after |
|---|---:|---:|
| High | 6.80 → 4.90 | 40.35 → 39.87 |
| Balanced | 6.90 → 5.00 | 53.97 → 39.22 |
| Low | 10.30 → 8.10 | 57.47 → 39.58 |

On High, median static draw calls fell from 104 to 56.5. The actor pass submitted the same geometry, and the CPU time to submit it fell from 3.30 to 0.63 ms at p95. For each setting, 12 paired views matched byte for byte on both the world and static layers. Admitted character IDs and silhouette masks with and without the world depth test matched across builds.

The High p95 changed by only 0.48 ms. The slowest frames varied substantially across runs and remain a concern. These measurements cover one machine and one match recording. The replay tool stores the recording in local scratch and records its digest in the report. A fresh recording will have different movement and timing.

A [separate live follow-up](live.json) with the final player covered 59.25 m over 12.58 seconds. On High it recorded 755 frames, a 16.7 ms median frame interval and a 16.8 ms p95. Different bot movement and changing system load prevent a direct speedup claim from this single match.

## Regression checks

* [Nine fitted screens](panels.json) have matching mesh and collision bounds. [All 24 crossings](crossings.json) passed walking, sprinting and crouching, with 72 total traversals. [Desktop](tour-1120.json) and [portrait touch](tour-320.json) each exercised all 72 stops and camera restoration.
* The original 19 walks retained 7,387 matching camera frames. Checks also covered 224 place traversals, 13 residential cases, the Rime Ferry courier in cover and both teams’ ground returns.
* [Light and shadow](lighting.json), [Canvas fallback](fallback.json) and [opt-in audio](audio.json) passed. Environment and footsteps start disabled. The audio check covers separate preferences, cue ducking, indoor reflections and waiting-room silence.

[Static test](../../../qa/frontline_static_check.py) · [Cover test](../../../qa/frontline_cover_check.py) · [Paired replay](../../../qa/frontline_replay_check.py) · [Server races](../../../qa/BotNavigationChecks/OpeningRaces.cs)
