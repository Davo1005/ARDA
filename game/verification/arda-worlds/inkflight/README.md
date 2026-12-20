# Inkflight · Coil Market

[Open the five proofs and the before/after viewer](index.html) · [Enter the market](http://127.0.0.1:5081/?world=tokyo) · [Build record](release.json)

[![A pilot lifts the lantern while a kingfisher flies a sealed letter past the sorting eye](plates/after/river.webp)](index.html)

Start **Market walk**. Leave the fish hall for the street. The print workshop sits across from the indigo curtains. Go in through either side door. Look above the hand roller, then turn to the paper windows. Leave through the opposite door and return to the curtains to continue the three original stops.

Five sheets tell the story in order. The machine inspects a letter. A red sun drops behind the hills. A kingfisher carries the letter on a thread. The repaired umbrella hides it. Across the water a boat waits under a gold sky. The marks on the top right give the order, even from the opposite door. The scene beneath the windows brings the pilot, the bird and the search beam together.

[![The original press and the five new proofs on the drying rail](views/after/webgl/table.webp)](index.html)

## What changed

Two files in the existing Coil Market module change. The district interior calls the new drawing functions on the tilted paper and beneath the south windows. The five old geometric marks become individual prints. The long block ends at 1.8525 m, below the sill at 1.90 m. It stands less than 14 mm proud of the plaster. No new room, trigger, sound, path, hit rule or collision surface is needed.

* [The 61 matched positions](views/comparison.json) include both doors, two stances, 1× and 2× in WebGL and Canvas. The eye-level view straight out the door is unchanged. [Six wide views](plates/plates.json) show the proofs and the river at 1440 × 810 in both releases. The offline viewer has 128 selectable room frames and five chapters. Drag its top divider across the river to compare editions.
* The [geometry check](views/comparison.json) verifies winding and bounds of every new triangle. The 200 retained workshop faces agree in order, material and position. The workshop goes from 430 to 1,323 triangles. The other 123,172 static triangles, shadow projection and [packed 512 × 512 shadow texture](edges/comparison.json) agree.
* [All 144 atlas photographs](atlas.json) retain their positions and hashes. The atlas keeps its original baseline. Compare the `after` revisions with [Leafpress](../leafpress/atlas.json) to isolate this release.

## Access, visibility and room checks

[Walking the print workshop](routes/README.md) takes both teams across the street entrances in both directions and at both heights. The eight traversals retain 5,104 movement updates with a minimum 437 mm spare clearance. All 224 bot legs completed without contact. Of 56 reciprocal probes, 16 remain clear and 40 blocked. The market and booth also retain their 832 bot legs. [The workshop replay](checks/README.md) has 62,784 shots, with 43,440 hits and 19,344 blocked. All 768 rendered masks match.

[The 24-world comparison](checks/regression.json) covers 384 starts, 150 cover positions, 2,368 visits, 384 pursuits, 3,072 opening races and 31 active rooms. The 22 guided walks retain 76 stops and 98 saved states. Across Coil Market, 523,200 distinct deterministic shot trials agree. All 400 straight and 108 offset shots at the counter keep visible targets on both renderers. The 310 mm opening and five partial silhouettes remain. Background and footsteps still start muted and saved choices remain independent.

**Known limitation.** At two other corners, `lane/0` and `return/0`, all 38 previously accepted offsets still hit without visible body pixels on either renderer. [The earlier investigation](../nutfall/checks/README.md) places the edge of the server target radius outside the visible model. The next test follows those poses through movement and separates body, hand and equipment visibility.

## Drawing time

[Paired WebGL draws](timing.json) use Chrome at 800 × 450 on the same Windows computer. Each camera has 96 interleaved six-frame blocks at three detail settings and two zooms. Both page creation order and the side drawing first vary. Times include a synchronized read and are in milliseconds. The last column is the median of paired differences between block medians.

| Camera | Median, old → new | p95, old → new | Paired change |
| --- | ---: | ---: | ---: |
| From the press to the river | 11.9 → 10.9 | 17.9 → 17.3 | -0.55 |
| Kingfisher close-up | 14.6 → 13.5 | 17.5 → 16.7 | -0.9 |
| Five drying sheets | 14.2 → 14.1 | 16.9 → 17 | 0.025 |
| East entry | 14.35 → 12.85 | 17.8 → 17.7 | 0.05 |
| Door control | 11.4 → 11.8 | 15.2 → 15.1 | 0.1 |
| All 2,880 draws per edition | 13.2 → 12.7 | 17.4 → 17.1 | -0.15 |

The two views across the river completed faster in both orders. The table, side entry and unchanged exit stayed within 0.10 ms of their paired controls overall. The pooled median change of −0.15 ms is small, and the direction of the overall difference changed with launch order. These measurements do not predict frame rates on another device.

## Two experiments kept out of the game

* [Seven hidden counter faces](edges/README.md) saved 14 triangles. The trial beat the identical override by 0.225 ms in one launch order and lost by 0.450 ms in the other. Across both orders its direct paired change against that override was +0.05 ms. All 142 counter views, 508 clearances and 572 motion masks agree. The full counter stays. The available device reported Intel UHD Graphics 770 through ANGLE D3D11. A second GPU remains untested.
* [Opening balance](routes/README.md) used 16 private layouts and 48 paths per layout. Increasing the west end at 111 from 25 to 26 mm changed nine routes while protecting no additional shot. At 108, 350 to 351 mm changed 17 routes. Even a combination stopping every static trial left 19 moving hits and changed 30 paths. Keep the existing layout and check depth independently of width.

## Reproduce

[Launch instructions for a different computer](../../../../context/START-HERE.md). The [clean checkout](portable.json) verified all 24 revisions and both changed assets from 1,313 Git runtime files on this computer. Both local ports matched the published build on 1,139 served assets. [Keyboard and emulated touch](live.json) completed Fish counter, Indigo curtains and Soba kitchen and retained progress after reload. A physical phone remains untested.

Use the .NET 10 SDK, Python 3.11+, Playwright, Pillow, Chrome and Node. Serve [Leafpress](https://github.com/Davo1005/ARDA/commit/fdcd5256a66d5be725bbc04c6cfe72e09e1cceeb) and this build in separate folders. Replace BEFORE and AFTER with the local origins. The first two commands verify the archived material offline. The subreports contain the room, rendering and native route commands.

```sh
python -B game/qa/inkflight_viewer.py
python -B game/qa/inkflight_routes.py verify game/verification/arda-worlds/inkflight/routes
python -B game/qa/inkflight_views.py BEFORE AFTER .local-check/replay/views
python -B game/qa/inkflight_plates.py BEFORE AFTER .local-check/replay/plates
python -B game/qa/inkflight_cost.py BEFORE AFTER .local-check/replay/timing.json
```
