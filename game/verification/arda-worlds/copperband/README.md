# Copperband · The paper copy

The AI erased a well from the Salt Archive survey. The crew kept the missing page and stamped it with a six-point crystal. Look for the crystal above the three copper dials. Their ivory pointers are part of the receiver. The crystal is the clue to follow.

| [Dewlace](../dewlace/README.md) | Copperband |
|---|---|
| ![Field radio before](views/before-webgl-dials-s-1.webp) | ![Copper rims under the crew's copy](views/after-webgl-dials-s-1.webp) |
| ![Reverse before](views/before-webgl-back-s-1.webp) | ![Reverse with matching indicators](views/after-webgl-back-s-1.webp) |

## Starting elsewhere

Use [the Armenian handoff](../../../../context/START-HERE.md) and a checkout of this release with Python 3.10+ and the .NET 10 SDK. From the project root run

```text
python -B game/qa/copperband_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -B game/qa/copperband_smoke.py --url http://127.0.0.1:5081`. The first check needs only the Python standard library. The second compares the running catalog and the three delivered assets against the [release record](release.json). A [clean copy](portable.json) started with 1,319 tracked files, including 1,237 web files. The [two local playthroughs](live.json) used ports 5080 and 5081 on the test machine.

1. Open [Salt Archive](http://127.0.0.1:5081/?world=salt-archive). Choose **Explore Salt Archive → Find the well → Salt**. The [2× view](story/after-salt-1120.jpg) shows the dials and both crystals. The regular 2× frame crops two bands and part of the register patch. Switch to [1×](story/after-wide-1120.jpg) or [expand 2× on a narrow screen](story/after-expanded-320.jpg) to see all three bands.
2. Choose **Wall → Fox → Case → Three → Rust → Mark well**. Follow [the survey](story/README.md) through water and the harvest. **Return to start** restores the entry point.
3. Open [the Armenian viewer](index.html) from the checkout. Select «Մոտիկից», then «Երկուսը» and drag the divider. The viewer covers 192 [scene pairs](views/comparison.json) and 30 [public story pairs](story/tour.json). [Four browser sizes](viewer.json) loaded all 444 pictures offline.

## What changed

[The radio](../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/salt-archive/ledger.js) now has a copper surround, brass upper lip, dark inset, ivory pointer and brass pivot on each knob. Both sides fit inside the existing octagonal caps. [The geometry test](fit.json) verifies winding, material reuse and every original face and vertex. The six caps add 30 faces, 198 vertices and 138 triangles. The paper copies, patches, tuning bands, controls and collision stay in place.

* [The atlas](plates.json) changed by 2,000 raw pixels at Salt peaks and 14 at Missing record. Charge bank matched exactly. The receiver also appears in seven standing views behind the archive. [All 144 saved pictures](atlas.json) have checksums.
* At 320 pixels the first test left the right pointer with zero bright pixels at 1×. Increasing its width and the other two from 0.17 to 0.24 of the cap radius gives three bright pixels each in that view. All eight public crops kept changes inside the projected caps. All 96 crystal samples matched.
* [The match checks](checks/README.md) cover all 24 maps, 384 starts, 150 cover positions, 3,072 opening races, 2,368 fixed visits and 384 pursuits. The six existing pursuit contacts and shelf contact on step 47 remain. Background sound and footsteps start muted. Explicit choices survived reload.
* Salt Archive kept 104 routes, 160 door returns, 96 shelter returns and 98 patrol legs. The directed starts had no direct hits. All 124,696 test shots reproduced the previous 896 angled hits. All 92,160 moving sight checks matched. Across both renderers, all 720 actor masks and 720 depth controls matched. Six WebGL samples at the radio touched silhouette edges. There were no interior changes.

## Render cost

[The timings](timing.json) compare two independent loads of Dewlace and one of Copperband. Each renderer measured 144 paired blocks across the close view, the signed view and the reverse at two magnifications and two quality settings. Times below are milliseconds. The last column compares the two Dewlace loads.

| Renderer | Before median / p95 | After median / p95 | Paired median change | Control |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 3.50 / 5.70 | 3.40 / 6.00 | 0.000 | 0.000 |
| WebGL 360 × 204 | 1.60 / 2.60 | 1.50 / 2.60 | 0.000 | 0.000 |
| Canvas 640 × 360 | 13.00 / 14.40 | 13.10 / 14.60 | +0.125 | 0.000 |

These are browser rendering measurements on the test PC. Touch input used emulation. Readability and performance on physical phones remain open.

## Private trials

* [Kiln Arcade](kiln/README.md) kept 128 deck arrival clocks and all 160 extra visits with a 327 × 80 mm return. The dense A6 to C7 test fell from 2,456 damaging shots to 336. Eight first sightings came later. The remaining gap and the narrow tolerance at the navigation boundary need a strafe test.
* [Breakwater](walk/README.md) reduced the first eye movement from 380 mm to 6.18 mm. Crouching at the start lowered the eye to 610 mm. Zooming during a pause 0.768 m along the route shifted it by about 100 mm. Neither prototype changes the live game.

## Repeat

Use Node 22+, Chrome, Playwright and Pillow. See [the match checks](checks/README.md) for the two builds and [the story checks](story/README.md) for captures. Replace OLD_URL and NEW_URL with their addresses. Use a disposable checkout for commands that replace evidence.

```text
node game/qa/copperband_fit.mjs .local-check/dewlace-live .local-check/copperband-final-live
python -B game/qa/copperband_tour.py verify
python -B game/qa/copperband_views.py capture --before OLD_URL --after NEW_URL
python -B game/qa/copperband_viewer.py
python -B game/qa/copperband_cost.py capture --before OLD_URL --after NEW_URL
python -B game/qa/copperband_kiln.py verify
python -B game/qa/copperband_walk.py verify
```

Use `verify` in place of the capture arguments to check saved views or timings.
