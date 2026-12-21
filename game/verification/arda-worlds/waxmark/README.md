# Waxmark · Water for the far bank

An AI gripper has jammed the sluice. The crew ties the flasks to a pale cord and sends water under a half-raised gate. The wax on the upper corner of each flask now bears the impression of the same worn tool.

| [Copperband](../copperband/README.md) | Waxmark |
|---|---|
| ![Original tab](views/before-webgl-seals-s-2.webp) | ![Pressed wax at close range](views/after-webgl-seals-s-2.webp) |
| ![Reverse before](views/before-webgl-back-s-1.webp) | ![Seals on the reverse](views/after-webgl-back-s-1.webp) |

## Starting elsewhere

Follow [the Armenian handoff](../../../../context/START-HERE.md) and use a checkout of this release with Python 3.10+ and the .NET 10 SDK. From the project root run

```text
python -B game/qa/waxmark_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -B game/qa/waxmark_smoke.py --url http://127.0.0.1:5081`. The first check uses the Python standard library. The second checks all 24 map revisions and the three art assets plus the [updated desktop stylesheet](fit/README.md). See [clean startup](portable.json), [release](release.json) and the [two live playthroughs](live.json).

1. Open [Tideglass Works](http://127.0.0.1:5081/?world=tideglass-works) and choose **Explore Tideglass Works → Send water**. On a phone [expand the 2× view](story/after-expanded-320.jpg) to see all three glints.
2. Choose **Find loop → Read gauge**. Look for the cord on the middle flask and the three drops over the gate. [Follow the delivery](story/README.md), try both wrong answers, then check the seals on the far bank.
3. Open the [Armenian comparison](index.html) from the checkout. Choose «Մոտիկից», «Երկուսը» and slide the divider. [Four browser sizes](viewer.json) loaded all 448 images. The viewer contains 192 [scene pairs](views/comparison.json) and 32 [story pairs](story/tour.json).

## Artwork and play

* [The flask mesh](../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/tideglass-works/flask.js) gained 54 faces, 216 vertices and 108 triangles. [The fit check](fit.json) keeps the impressions 4.5 mm inside the original tabs at the narrowest margin. It verifies winding, clearance around the pale centre, all original faces and vertices, materials and placements.
* [Two atlas photographs](plates.json) changed by 442 raw pixels at Half gate and 72 at Water point. Gate fault matched. [The other 142 files](atlas.json) kept their hashes. In the scene set 164 pairs differ. Some 360-pixel views blend the relief at 1×. Four of 48 centre samples blend with the new edge on the distant 320-pixel 1× views. The brass drop and centre splice probes all matched.
* [Both teams](checks/README.md) kept 88 routes, 82 patrol legs, 96 door returns and 128 deck races. All 92,160 moving sight checks matched. All 256 spawn centre lines stayed blocked. Out of 129,056 test shots, the same 424 angled hits reached Amber 6. The 1.625 s median deck timing gap remains.
* All 24 worlds kept 384 starts, 150 cover positions, 2,368 fixed visits, 384 pursuit arrivals and the existing six pursuit contacts. The 720 actor masks and 720 depth controls matched. Background sound and footsteps start muted and personal settings survive reload. Independently timed room samples varied. The deterministic routes, shot results and 3,987 compiled method bodies matched.

## Render cost

[Timings](timing.json) in milliseconds compare two independent loads of Copperband and one of Waxmark. Each renderer used 144 paired blocks at the close view, Half gate and reverse, with two zoom levels and two settings. The control compares the Copperband loads.

| Renderer | Before median / p95 | After median / p95 | Paired median change | Control |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 2.90 / 4.50 | 2.80 / 4.40 | -0.025 | -0.050 |
| WebGL 360 × 204 | 1.20 / 1.70 | 1.20 / 1.70 | 0.000 | 0.000 |
| Canvas 640 × 360 | 12.70 / 14.10 | 12.70 / 14.10 | 0.000 | 0.000 |

These changes are within the variation measured in the controls. Touch checks used Chrome emulation. Physical phone performance and readability remain open.

## Separate studies

* [The desktop fix](fit/README.md) shipped after the art comparison. The viewer retains the earlier captures so both art versions use identical dimensions. The final layout includes the full keyboard hint and picture at both opening stops.
* [Kiln Arcade](kiln/README.md) preserved 128 deck clocks and 160 visits. The trial took away C7’s reply at all 26 previously mutual positions. Keep the existing screen.
* [Breakwater](walk/README.md) kept 272 choices, 32 ordinary controls and 12 postcards. A new stance trial raises the crouching eye from 610 to 950 mm and holds the requested bearing. A second touch while walking did not toggle zoom in either copy. Keep the camera private.

## Repeat

Use Node 22+, Chrome, Playwright and Pillow. See [the match checks](checks/README.md) for the two builds and [the tour](story/README.md) for captures. Replace OLD_URL and NEW_URL with their addresses. Use a disposable checkout for commands that replace evidence.

```text
node game/qa/waxmark_fit.mjs .local-check/copperband-final-live .local-check/waxmark-live
python -B game/qa/waxmark_tour.py verify
python -B game/qa/waxmark_views.py capture --before OLD_URL --after NEW_URL
python -B game/qa/waxmark_viewer.py
python -B game/qa/waxmark_cost.py capture --before OLD_URL --after NEW_URL
python -B game/qa/waxmark_kiln.py verify
python -B game/qa/waxmark_walk.py verify
python -B game/qa/waxmark_layout.py verify
```

Use `verify` instead of the capture arguments to check saved views or timings.
