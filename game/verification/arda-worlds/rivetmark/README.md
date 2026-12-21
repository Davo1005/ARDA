# Rivetmark · A way under the broken rail

An AI sentry reports a clear track. On the survey van the crew painted two broken rails above a line of bootprints. Each open hexagonal hole now has a worn metal rim. Across the viaduct the scanner draws an uninterrupted blue joint. The passengers need the path below the arches.

| [Potsherd](../potsherd/README.md) | Rivetmark |
| --- | --- |
| ![Upper plate](views/before-webgl-washer-s-2.webp) | ![Worn edges on four open holes](views/after-webgl-washer-s-2.webp) |
| ![Other side](views/before-webgl-back-c-2.webp) | ![Footprints under the fracture](views/after-webgl-back-c-2.webp) |

## Starting elsewhere

Use [the Armenian handoff](../../../../context/START-HERE.md) with Git, Python 3.10+ and the .NET 10 SDK. In the checkout root at this release run

```sh
python -B game/qa/rivetmark_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -B game/qa/rivetmark_smoke.py --url http://127.0.0.1:5081`. The standard library is sufficient for verification. [Clean startup](portable.json) used 1,319 tracked inputs. [The release](release.json) has 1,237 uncompressed assets. Each local player port served 1,145 checked files. Local accounts, stored settings, databases and running processes stay on their original machine.

1. Open [Opal Viaduct](http://127.0.0.1:5081/?world=opal-viaduct) and choose **Explore Opal Viaduct → Find the kite**. Look above the bootprints. For a small screen choose Expand at 2×. Follow **Map → Gate → Kite → Two → Under → Car**. **Light span** starts on the other side of the track.
2. In [Reedline Conservatory](http://127.0.0.1:5081/?world=reedline-conservatory) take the front line and crossing to the outpost. Use **Crew mark** and **Nursery lamp**. The desktop picture and keyboard hint now fit together. Try opening and closing the journal.
3. From a local checkout open the [Armenian comparison](index.html), choose **Մոտիկից → Երկուսը** and slide the divider. **Մյուս կողմից** shows the reverse. **Օդապարիկը** includes the wrong turn at the scanner. [Four window sizes](viewer.json) loaded all 448 photos.

## What changed

* [Outpost framing](layout/README.md) covers 816 paired states. The desktop rule lets the scene shrink below a wrapping toolbar when the platform button is available. At 1120 × 790 all 316 affected visits now fit, including 82 where the picture had extended below the screen. The other 294 states of the main sweep kept their canvas bounds. Touch sizing remains unchanged.
* [Survey van](fit.json) gained 16 open washers in 96 faces and 192 triangles. Removing the added vertices recovers the previous model. The top row follows the slope of the glass, the lower row the door. All 966 placements and all other meshes matched. [Two current atlas views](plates.json) changed by 255 and 482 raw pixels. The other 142 [saved photographs](atlas.json) matched.
* [Controlled views](views/comparison.json) include both faces, two stances, two zooms and four render settings. The van changed in 160 pairs. All 32 views of the scanner and chart matched. [Public play](story/README.md) adds 32 photo pairs. [Actual stories](live.json) and [outpost checks](layout/live.json) ran on both player ports. At 320 × 568 the regular Crew detour has only 71.16 CSS px of picture. Its smallest holes can blend into the rim. Expand gives 454 px.
* [Gameplay checks](checks/README.md) covered 24 maps, both teams, 384 starts, 150 cover positions, 2,368 fixed visits and 384 pursuit arrivals. Opal retained 112 routes, 90 patrol legs, 92,160 moving sight checks, 31,640 timed positions and 129,056 controlled shots. Both teams won 64 opening races. Existing off-centre spawn hits and two Opal pursuit contacts remain. Three WebGL pixels picked up a different background colour at the outer edge of a character. The silhouette and depth masks matched.
* Sound starts with ambience and footsteps off. Saved preferences survived reload. Independent live bot battles varied with the room clock. The controlled trials retained the same outcomes.

## Frame timing

[Three rendering modes](timing.json) measured the close mark, Broken span and the reverse. Numbers are milliseconds. Each mode used 144 paired blocks with 864 completed frames per release. The control compares two separate loads of Potsherd.

| Renderer | Before median / p95 | After median / p95 | Paired median change | Control |
| --- | ---: | ---: | ---: | ---: |
| WebGL 800 × 450 | 3.30 / 5.30 | 3.30 / 5.20 | 0.000 | 0.000 |
| WebGL 360 × 204 | 1.40 / 2.30 | 1.40 / 2.20 | 0.000 | 0.000 |
| Canvas 640 × 360 | 13.30 / 16.80 | 13.30 / 16.70 | 0.000 | -0.050 |

The paired median change was zero in every mode on this computer. The 95th percentile fell by 0.10 ms in each mode. These measurements cover one machine. Touch checks used Chrome emulation.

## Work kept in separate copies

* [Small portrait screens](pocket/README.md) gained 50 px of picture at 320 and 340 in both trials. Trimming only the last actions kept their order. [Landscape screens](landscape/README.md) fitted both signs and gave the journal its own scrolling list. Both changes need checks across the other eligible stops and actual phones.
* [Kiln Arcade](kiln/README.md) keeps the original screen. Moving Amber 6 in 1 mm increments showed that a shallow return takes away every reply at Cyan 7’s +79 mm stop. The experiment covered 1,676,376 shots.
* [Breakwater](walk/README.md) kept 272 choices. A third finger on the scenery used to trigger a stale zoom when the lens finger lifted. An isolated fix rejected all four unwanted changes.
* [Cinder Library](ribbon/README.md) has a trial stitch on the gold bookmark. A small turn at 2× can show the entire fork and the three radio dials together. It leaves the survey position fixed.

## Repeat

The deeper checks use Node 22+, Chrome, Python Playwright and Pillow. For paired runs use the [baseline](https://github.com/Davo1005/ARDA/commit/489de278359a88e509e422c41b823f792e4569f8) and Rivetmark in separate publications. See [the match guide](checks/README.md) for native bot checks. Use a disposable checkout for capture commands that replace saved evidence.

```sh
node game/qa/rivetmark_fit.mjs .local-check/potsherd-final-live .local-check/rivetmark-live
python -B game/qa/rivetmark_tour.py verify
python -B game/qa/rivetmark_layout.py verify
python -B game/qa/rivetmark_views.py verify
python -B game/qa/rivetmark_cost.py verify
python -B game/qa/rivetmark_viewer.py
python -B game/qa/rivetmark_kiln.py verify
python -B game/qa/rivetmark_walk.py verify
python -B game/qa/rivetmark_pocket.py verify
python -B game/qa/rivetmark_landscape.py verify
python -B game/qa/rivetmark_ribbon.py verify
```

To collect paired views or timings, use `capture --before OLD_URL --after NEW_URL` instead of `verify` on the views and cost drivers.
