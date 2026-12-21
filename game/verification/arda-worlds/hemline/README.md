# Hemline · The fifth book

[See both versions in Armenian](index.html) · [Play Cinder Library](http://127.0.0.1:5081/?world=cinder-library) · [Previous release](../rivetmark/README.md)

The index lists four volumes. The binders hid the next transmission schedule in a fifth. Follow the circuit to Field radio, choose **Binders’ stamp** and look at the big open book above the case. At 1× a folded red edge and nine stitches run along the forked gold bookmark on either face. The three knobs and the little flat mark on the latch are unchanged.

For the story choose **Find book five → Shelf → Four → Ring → Signal → Window → Send**. The last stop opens at 2×. On desktop and narrow portrait screens the page is off the left edge. Return to 1× to see it all or drag left about an eighth of the picture. [The story photos](story/README.md) show both positions. A [private framing test](bearing/README.md) recovers all nine stitches at 2× on five screens. It also affects the normal bearing, so this release keeps the original cameras.

| View | Rivetmark | Hemline |
|---|---|---|
| Ribbon, close | [Before](views/before-webgl-seam-s-1.webp) | [After](views/after-webgl-seam-s-1.webp) |
| Other face | [Before](views/before-webgl-rear-s-1.webp) | [After](views/after-webgl-rear-s-1.webp) |
| Actual Crew view | [Before](story/before-crewWide-1120.jpg) | [After](story/after-crewWide-1120.jpg) |
| Two destinations at 320 px | [Before](pocket/before-crew-320.jpg) | [After](pocket/after-crew-320.jpg) |
| Journal at 844 px | [Before](landscape/before-844-journal.jpg) | [After](landscape/after-844-journal.jpg) |

## Touch controls

At Broken span the 320 × 568 frame grows from 71 to 121 CSS px. [Portrait tests](pocket/README.md) cover the two worlds with both destination buttons and the walk toggle. In landscape, the journal scrolls beside the scene. [Across 24 worlds and ten extra circuits](landscape/README.md), outer scrolling fell from 401 to zero among 876 sign observations. The separate 33 story and 20 cover observations that required a scroll still do. These are Chrome touch simulations. A raised top inset in portrait needs further device testing.

## Starting elsewhere

Install Git, .NET 10 SDK and Python 3.10 or newer. Follow [the handoff](../../../../context/START-HERE.md) for clone and update commands. From this release’s repository root run the offline check, then start the game.

```sh
python -B game/qa/hemline_smoke.py
python tools/run_local.py --port 5081
```

With the game open, use a second terminal in that directory.

```sh
python -B game/qa/hemline_smoke.py --url http://127.0.0.1:5081
```

This standard library check reads the [release](release.json), [portable build](portable.json), [atlas](atlas.json), [image changes](plates.json), rendering evidence and QA records. It checks the actual 144 atlas files and the 226 before/after pairs. With a URL it checks health, the 24 revisions and the served bytes of the three changed files. Local profiles and databases stay on the original machine.

## Verification

- Built from 1,319 staged inputs and compared 1,237 packaged web files. Checked 1,145 HTTP assets per player port. Only [the field case](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/cinder-library/bookmark.js), [its current atlas view](../../../work/full-game/PrismYard.Server/wwwroot/assets/sector-atlas/10-crew-now.webp) and [the stylesheet](../../../work/full-game/PrismYard.Server/wwwroot/yard.css) changed in the game. Cinder Library is the sole revision change. Use the CSS digest to distinguish builds in the other 23 worlds.
- [Geometry](fit.json) adds 24 faces and 96 vertices on the existing case, leaving at least 4.59 mm between threads and fold edges. [192 paired views](views/comparison.json) include two heights, two magnifications and four renderer settings. The seam changes 152 pairs. The relay, index and standard 2× stamp are unchanged. The other [34 pairs](story/tour.json) follow real controls. The [viewer](viewer.json) loaded every pair at four widths.
- [Team and bot checks](checks/README.md) cover 384 starts, 150 cover locations, 22 walks, movement, player visibility, default silence and restored preferences. Cinder Library retained 128 routes, 34 patrol turns, 128 door returns, 760 damaging shots out of 129,056, and all 92,160 moving sight samples. All ten occupied views preserved silhouettes in both renderers. A few WebGL silhouette edge colours changed as the background changed.
- On both local player ports, [the story](live.json), [portrait visit](pocket/live.json) and [landscape journal](landscape/live.json) matched the candidate. The story checks used touch on 5081 and keyboard on 5080.

## Rendering cost

Local Chrome measurements in ms. Each game column gives the median and 95th percentile of 864 completed renders. Deltas compare paired block medians. The control repeats the original build. These timings cover the stamp, centre and seam, and cannot predict device frame rates.

| Renderer | Rivetmark | Hemline | Paired change | Repeat change |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 3.80 / 5.90 | 3.90 / 6.00 | +0.025 | +0.050 |
| WebGL 360 × 204 | 1.80 / 2.80 | 1.80 / 2.70 | 0.000 | 0.000 |
| Canvas 640 × 360 | 14.70 / 16.50 | 14.70 / 16.30 | +0.050 | 0.000 |

[Timing summary](timing.json) · [Raw blocks](timing.json.gz). To check the saved evidence, run these commands from the repository root. Browser recaptures require Chrome and Python Playwright. See the linked guides for the extra dependencies of their recording tools.

```sh
python -B game/qa/hemline_cost.py verify
python -B game/qa/hemline_views.py verify
python -B game/qa/hemline_tour.py verify
python -B game/qa/hemline_landscape.py verify
python -B game/qa/hemline_pocket.py verify
python -B game/qa/hemline_bearing.py verify
```
