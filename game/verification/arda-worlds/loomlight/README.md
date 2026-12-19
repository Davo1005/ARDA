# Loomlight · Small screens

[Compare 24 views](index.html) · [Tideworks player crops](saffron-views.jpg) · [Library player crops](cinder-phone.jpg) · [Settings](settings.png)

In the lobby, open **Settings → Smooth edges on small screens**. The choice starts off, persists in this browser and applies to Explore and matches. For WebGL views up to 480 logical pixels wide and 1,024 high, it samples two rows per output row before resolving the world layer. Larger views and the Canvas fallback use their original path. The camera, HUD and scope keep their original coordinates. The setting does not change movement, collision, cover, hits, bots, detail or audio.

The gallery compares Winder (`78b3beb9`) on the left with smoothing on at the same first tour stop on the right. Each half is a 360 × 204 world layer on a plain background. Use the full image link to inspect the original pixels. The player tests use separate poses.

## Does a player behind cover appear in the frame?

A visible sample means at least one pixel of the intended recipient survived the depth test and final resize. The same angle can appear in multiple tests. Counts below belong to separate sets.

| Test at 360 × 204 | Samples | Original visible | Smoothing on | Newly hidden |
|---|---:|---:|---:|---:|
| [Saffron Tideworks](saffron-index.json) · dense hits, each of three detail levels | 692 | 657 | 682 | 0 |
| [Cinder Library](cinder-visibility.json) · mixed occupied and duel poses | 540 | 368 | 540 | 0 |
| [All 24 worlds](saffron-survey.json) · independent High survey | 1,821 | 1,638 | 1,648 | 0 |

* **Tideworks.** All 25 gains also changed [ordinary colour](saffron-color.json), by only 6–17 levels out of 255 at their strongest channel. The [remaining ten](colour-a7-c5.png) all run from A7 to C5. The [C8 → A7 controls](colour-c8-a7.png) include the six earlier regression cases. All 34 stayed visible. All [44 blocked shots](saffron-controls.json) stayed hidden. At 800 × 450 the [692 masks](saffron-depth.json) matched across all three detail levels.
* **Library.** At 328 × 416, coverage rose from 364 to 540. All 96 blocked samples remained hidden at both narrow sizes. Inspect the [cached frames](cinder-cache.json) and [normal colours](cinder-visibility.json) before judging recognizability.
* **Other views.** In the 24-world survey, 856 samples lost some total opacity. A faint silhouette can be harder to spot even if it occupies more pixels. At the [334 × 585 match size](variant-cases.json), 29 of 38 Tideworks misses and all 103 Library misses gained coverage at High. The [practice room](practice.json) separately confirms that changing the viewport during a bot match switches sampling off and back on.

## Ink Junction in portrait

In [23 archived poses](ink-pilot.json), raw sampling recovered 13 targets at 360 × 204. The other ten are crouched C5 → crouched A5. At 800 × 450 all 23 stayed visible with identical masks. At 334 × 585 the raw option removed the final pixel in `c5>a5/CC/96` on all tiers. The unfiltered image retained 14 targets, the filtered image only 13. These measurements replay archived camera poses, with no new damage simulation.

The player therefore uses the original sampling for Ink Junction when the game view is taller than it is wide. This exception applies to Explore and matches. [Explore rotation](smoothing.json) and [practice room rotation](ink-match.json) confirm sampling resumes on narrow landscape views without resetting the saved preference. The “on” rows in the pilot deliberately force the renderer for comparison.

## Cost and limits

On desktop Chrome with Intel UHD 770, [Library High](cinder-timing.json) took a median 4.2 ms off and 6.3 ms on at 360 × 204, including readback. [Tideworks timings](colour-timing.json) also include a portrait test. These measurements include synchronization. They cannot predict phone frame rates. There was no physical handset test.

The [alternative sampling study](colour-study.json) compares the shipped option with temporary 720 × 306 and 720 × 408 renders. Both alternatives recovered the ten missing hits. At 720 × 306 their peak contrast was only 5–9/255 and 24 of 34 control poses lost peak contrast relative to the shipped option. In [variant cases](variant-cases.json), scale is the pair of horizontal and vertical raster multipliers and peaks measure mask opacity. Only [1, 2] is available in the game. Leave smoothing optional pending a handset test.

## Verification

* [Settings, cache, resize boundaries and RGBA hashes](smoothing.json) cover all worlds. With smoothing off, the sampled world layers matched Winder. The settings screenshot has footsteps deliberately enabled to check independence. [Fresh audio](audio.json) starts with both ambience and footsteps off.
* [Tideworks](saffron-sight.json) and [Library](cinder-sight.json) kept all 92,160 directional sight checks each. Compare [Tideworks before](saffron-earlier.json) and [after](saffron-return.json), or [Library before](cinder-earlier.json) and [after](cinder-return.json) for both teams, crouching, contacts, cover and bot paths.
* Ten race suites compared 3,456 runs across 24 worlds. [Walks](paths.json), [crossings and paired photographs](crossings.json), [320 px tours](tour-320.json) and [1,120 px tours](tour-1120.json) check routes and camera returns. Bots registered impacts in all eight 90-second Classic and Gun Game rooms across [Tideworks](saffron-rooms.json) and [Library](cinder-rooms.json). These short runs do not measure match balance.
* [Default views](views.json), [Canvas fallback](fallback.json), [static geometry](static.json) and [default performance](performance.json) are separate from the opt-in timings. The shared renderer changes map revisions across the catalogue.

[Repeat the comparison](../../../../context/TECHNICAL.md#loomlight-checks) · [Work queue](../../../../tasks/engineering/city-exploration.md#next-in-line) · [Previous release](../winder/README.md)
