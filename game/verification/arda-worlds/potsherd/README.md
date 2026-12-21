# Potsherd · The gardeners’ seed mark

The sorter marked a moth as a pest. Gardeners left a trail of blue dots and sealed the moonbell seeds in a vault. Look under the brass edges of the three pots. A seed impression and two cord holes now distinguish the clay tags from the lights above them.

| [Waxmark with the desktop fix](../waxmark/fit/README.md) | Potsherd |
| --- | --- |
| ![Pale labels](views/before-webgl-stamp-s-1.webp) | ![Pressed clay tags](views/after-webgl-stamp-s-1.webp) |
| ![Pots from the other side](views/before-webgl-back-s-1.webp) | ![Reverse faces](views/after-webgl-back-s-1.webp) |

## Starting elsewhere

Follow [the Armenian handoff](../../../../context/START-HERE.md) with Git, Python 3.10+ and the .NET 10 SDK. From the repository root at this release run

```sh
python -B game/qa/potsherd_smoke.py
python tools/run_local.py --port 5081
```

In another terminal run `python -B game/qa/potsherd_smoke.py --url http://127.0.0.1:5081`. The verifier uses the Python standard library. It checks every world revision and fetches all three updated files. Use a fresh browser profile to check the muted defaults. A returning player keeps their own settings. Local accounts and databases stay on the machine that created them.

1. Open [Reedline Conservatory](http://127.0.0.1:5081/?world=reedline-conservatory) and select **Explore Reedline Conservatory → Save a bloom → Notice → Pipe → Wings → Two → Reeds**. The wind carries reeds. Pause here to inspect the pots. Expand is below them on the right.
2. Return through **Pollen → Bells → Vault → Light**. From Nursery lamp the pots face the other way. The centre lamp still shines amber. Try **Guide moth** for the flight.
3. Open the [Armenian comparison](index.html) from the checkout. Choose **Մոտիկից → Երկուսը**, drag the divider, then try **Մյուս կողմից**. The **Թիթեռը** tab shows the [public tour](story/README.md) including the false lead.

[Clean startup](portable.json) used 1,319 tracked inputs. Both [local player ports](live.json) matched the [release](release.json) with 1,237 packaged assets and 1,145 served files checked on each. The [viewer](viewer.json) loaded 448 images at each of four widths. The gallery has 192 controlled camera pairs and 32 screenshots of actual play.

## Reading the results

* [Mesh fit](fit.json) checks both sides. The existing leaves, bulbs, faces and placements remain intact. Six tags add 48 faces, 276 vertices and 180 triangles on the reed bed. Each clears the brass edge by at least 5.125 mm. [Reed cuttings](plates.json) changed by 1,604 raw pixels. The other 143 [atlas photos](atlas.json) retained their hashes.
* Of [192 camera pairs](views/comparison.json), 152 changed. Neither Charge bank nor Nursery feed changed. The [layout test](layout/README.md) compared the preview to the corrected interface in 45 states. At 320 × 568 the former button overlapped 81 of 222 changed pixels on the right tag. All 48 sampled tag centres darkened, no sampled differences are beneath controls in the final 16 frames and all 39 visible lamp samples match.
* The [match checks](checks/README.md) used the art preview. The [final package comparison](final.json) links that run to the shipped client. Both have the same server, all 24 revisions and all static files except the placement guard in `client.js`. The [story](story/tour.json), timing and live tests used the corrected version. The ordinary visit at 1120 × 790 still extends 47.27 px below the screen at two outpost stops. The 844 × 390 story panel has 38 px of scroll.
* Both teams retained their routes to cover, ramps and the lower crossing. All 168 routes, 106 patrol legs, 92,160 sight samples and 129,056 controlled shots matched. The 704 hits include pre-existing angles between starts. The 24 worlds retained 384 starts, 150 cover positions and 2,368 fixed visits without wall contact. The six existing pursuit contacts across the full roster remain. Two repeats matched six Breakwater backgrounds that differed in an initial capture. Separately timed bot fights varied.

## Render cost

[Recorded times](timing.json) in milliseconds include GPU completion for WebGL. Each mode compares 144 paired blocks at the seed mark, Reed cuttings and Nursery lamp. The control compares two loads of the earlier build. Each before and after column contains 864 frames per mode.

| Renderer | Before median / p95 | After median / p95 | Paired median change | Control |
| --- | ---: | ---: | ---: | ---: |
| WebGL 800 × 450 | 3.40 / 5.80 | 3.40 / 5.60 | 0.000 | +0.025 |
| WebGL 360 × 204 | 1.50 / 2.30 | 1.50 / 2.30 | 0.000 | 0.000 |
| Canvas 640 × 360 | 13.20 / 14.30 | 13.20 / 14.40 | 0.000 | 0.000 |

The paired median was unchanged on this computer. Canvas p95 rose by 0.10 ms. Touch used Chrome emulation. Physical phone performance and legibility still need a device check.

## Private tests

* [Visit outpost](outpost/README.md) fits the desktop keyboard hint in four private layouts. Other worlds share this button. Check their ordinary visits before applying the style.

* [Kiln Arcade](kiln/README.md) retains its screen. The shallow return postpones C7’s first reply from 79 to 340 mm. All 13 versions preserved the route clocks.
* [Breakwater](walk/README.md) now has a separate camera trial in which a second finger can change zoom during a walk. Check interruptions and real touch hardware before moving any camera code into the game.

## Repeat

Detailed checks use Node 22+, Chrome, Playwright and Pillow. For the paired captures use the [baseline commit](https://github.com/Davo1005/ARDA/commit/60d3b60c062daa55628e5586667aeb67fe01266e) and this release. The [match guide](checks/README.md) describes how to recreate the intermediate build. Use a disposable checkout for commands that replace evidence.

```sh
node game/qa/potsherd_fit.mjs .local-check/waxmark-fit-live .local-check/potsherd-final-live
python -B game/qa/potsherd_tour.py verify
python -B game/qa/potsherd_layout.py verify
python -B game/qa/potsherd_views.py verify
python -B game/qa/potsherd_cost.py verify
python -B game/qa/potsherd_viewer.py
python -B game/qa/potsherd_kiln.py verify
python -B game/qa/potsherd_walk.py verify
```

To capture new views and timings, use `capture --before OLD_URL --after NEW_URL` instead of `verify` on the views and cost drivers.
