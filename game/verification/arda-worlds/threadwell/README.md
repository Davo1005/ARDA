# Threadwell · Salt Archive

[Compare the two editions offline](index.html) · [Open the game](http://127.0.0.1:5081/?world=salt-archive) · [Release manifest](release.json)

[![A lantern keeper walking below the machine eye on the eastern face of the cabinet](views/after/webgl/bend.webp)](index.html)

Start at Salt peaks and look toward the archive drawers. A lamp marks each approach to the east end of shelf 20. The lantern keeper carries a gold thread through the pass below the machine's search beam. Follow the three knots beneath the coat. The people can still find their way through the pass after the machine removes it from the register.

## The corner

The [new panels](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/salt-archive/threadwell.js) recess the drawings 6 mm into the existing steel post and rubber grip. The outer handle ends exactly at x 22.325 m. Its normalized centre is 0.484 and half its width is 0.016. The revised shelf has 2,005 triangles, up from 1,548. [Both renders](views/comparison.json) retain the same bounds, lighting and 26,982 faces outside that group. The gallery covers eight viewpoints, standing and crouching, two zooms and two engines. The full archive contains 244 map photos and 64 room photos.

On the gallery's second panel, select **A2 → C5** and step from 12 to 15. In the fully occupied room, A2 hits the nearer C2 first. The [shot crosses the 450 mm target](routes/README.md) while the original standing Fitter remains hidden. On tick 14 the body is 3.91 mm inside the projected corner. On tick 15 the first body pixels appear just as the shot begins to reach C5. The [582 matched measurements](edges/README.md) separate body, gear and boot shadows. Counts agree across builds. Three Canvas samples differ in peak colour by one level. Other models and walk poses can emerge earlier.

The corner is easier to identify. The radius, shot priority and visible-contact discrepancy remain. The [A1 steering trial](routes/tangent.json) also stays in QA. The final variant avoids the adjacent shelf and reaches the first stop in 510 ticks, down from 606, with four adjustments. It preserves the 2,368 global visits, 384 pursuits and 3,072 opening races. Retargeting and CPU costs still need a live stress test.

## Running the same game elsewhere

The [shared cabinet selector](../../../work/full-game/PrismYard.Server/wwwroot/assets/frontline-art.js) participates in all 24 revision hashes. Only Salt Archive selects the new panel. The [regression](checks/README.md) restored all 98 previous walk states and checked silent starts, saved audio choices, both teams, all 24 story exits and the well and orchard controls. Of 144 station backgrounds, only Salt peaks and Archive drawers at 1× changed. All 720 actor masks matched. Regenerating the [72 current atlas views](atlas.json) changed only `06-crew-now.webp`. All previous historical images remain.

- [Local play](live.json) passed the five stops, resume, reload and replay on keyboard at 5080 and emulated portrait touch at 5081. Both ports served all 1,136 checked assets. The package matched 1,228 source assets.
- [A separate clean start](portable.json) used 1,310 files from the Git index, including the runtime, pricing, draft manifest and launcher. On this Windows host, `python tools/run_local.py` started with an isolated data directory. All 24 map identifiers, Salt Archive layout revision and four changed HTTP assets matched the published package. This check used a second folder on the same computer. Local profiles and running servers stay on their respective machines.

## Rendering

[Paired draws](timing.json) in Chrome at 800 × 450 alternate six-frame blocks across three settings with the page order reversed on the second run. Times are milliseconds through WebGL finish. Positive differences indicate more time in Threadwell.

| View | Median, old → new | 95th percentile, old → new | Paired median difference |
|---|---:|---:|---:|
| South drawers | 3.9 → 3.9 | 6.7 → 7 | 0.05 |
| North drawers | 4.4 → 4.6 | 6.6 → 6.9 | 0.1 |
| Keeper | 6.05 → 6.2 | 9 → 9.4 | 0.3 |
| Turning toward the lamp | 5.6 → 5.7 | 8.5 → 8.6 | 0.15 |
| Charge bank control | 4.25 → 4.2 | 7.3 → 7.5 | 0 |
| All 2,880 draws per edition | 4.6 → 4.7 | 8.3 → 8.6 | 0.1 |

The east view costs an extra 0.30 ms in the paired comparison. Both page orders show some cost at each illustrated angle. The charge bank control has zero median change. Try fewer small disk segments in isolation. These local results exclude physical phone measurements.

## Coil Market

A [separate browser trial](counter.json) tested the market shutter on this release. Of 21 solid boxes, seven faces are completely inside other boxes. All four corners of each face lie at least 2 mm inside one other solid. Omitting them removes 14 of 1,654 triangles. Both prints, the 31 cm gap and the original 71 WebGL and 71 Canvas views match. Each of 508 recorded successful lines still clears opaque scenery before the target. The 72 blocked counter views retain the same five partial silhouettes.

Each column gives the median paired difference in milliseconds for 24 six-frame blocks at high detail. Negative values favour the test version. The labels describe which page was opened first.

| View | Original first | Trim first | Trim first, repeat | Original first, repeat |
|---|---:|---:|---:|---:|
| Counter | -0.3 | -0.275 | -0.025 | -0.8 |
| Bench | -0.05 | -0.3 | +0.05 | +0.25 |
| West end | -0.825 | -0.525 | -0.075 | -0.375 |
| Opening | -0.15 | -0.15 | -0.275 | -0.2 |

The bench changed direction in the repeated runs. Background work overlapped part of these measurements. A fresh run with identical control pages is needed to estimate the noise. The published shutter retains every face.

## Repeat

Use the .NET 10 SDK, Chrome, Node, Python 3.11+, Playwright, Pillow and NumPy. Publish [Springseal](https://github.com/Davo1005/ARDA/commit/0095819b905b19e3787b6be5793f65e157e9014d) and Threadwell into separate directories. Start each on its own loopback port. The [world](checks/README.md), [route](routes/README.md) and [actor](edges/README.md) reports list their commands. Adjust the folders and ports as needed.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7195'
$out = '.local-check/threadwell-review'
python -B game/qa/threadwell_views.py $before $after "$out/views"
python -B game/qa/threadwell_cost.py $before $after "$out/timing.json"
python -B game/qa/threadwell_counter.py .local-check/threadwell-live $after "$out/counter.json"
python -B game/qa/threadwell_viewer.py --screens "$out/gallery"
python -B game/qa/threadwell_routes.py verify game/verification/arda-worlds/threadwell/routes
$keys = (Invoke-RestMethod "$after/api/worlds").worlds.key
python -B game/qa/refresh_sector_atlas.py $after game/verification/arda-worlds/springseal/atlas.json "$out/plates" @keys
```
