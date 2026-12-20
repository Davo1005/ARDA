# Quillfire · Coalclay

[Open the nine tiles](index.html) · [Print the ceramic designs](tiles/Coalclay.svg) · [Visit Coalclay](http://127.0.0.1:5081/?world=gyumri) · [Start on another computer](../../../../context/START-HERE.md)

[![A hoopoe carries a spark past the cut feeder on the new kiln wall](views/after/hoopoe-webgl.webp)](index.html)

In **Explore world** choose **Light a kiln**. Follow the copper key from the jar to the power reel. Choose **Feather**, **Right kiln** and **Turn key**. Use **Tile** to find the three stitches. The existing Courtyard walk still visits Carriage arch, Potter’s wheel and Apricot courtyard.

In the offline viewer, pick a tile to see it from the street. Move the divider over the wall. The large tile downloads the selected design. The top link saves the set. Switch to **Վառարան → Canvas → 1×** to compare the return view. Use the arrows to inspect the three kilns, the marked door, the flame and the original jar.

## What the potters left

On the retaining wall, nine ceramic panels lead from the machine eye and cut line through a repaired bowl to a hoopoe carrying an ember. The last tile imagines all three chimneys working again. Only the original right-hand door can light in play.

The panels fit the existing recesses below the snow sill. [Street views](views/comparison.json) verify nine legal standing positions, both renderers and the depth and boundaries of all 288 faces. The artwork uses 705 triangles. The kiln badge grew from 52 to 77 triangles. Only these two meshes changed. The SVGs project the same painted faces frontally, in depth order, using their unlit glaze colours.

## Visibility, movement and cost

* [Shaft measurements](edges/README.md) show why the thin third shaft disappeared. Every scanline missed the sample centres in the old software buffer. A broader ivory rib and darker backing raise the three Canvas counts from 9, 13 and 0 to 20, 23 and 27 in the 800 × 450 return view. The third shaft sits on the viewer’s left. All 240 kiln comparisons improved. All 60 jar measurements and four jar pictures stayed unchanged.
* [Approaches and cover](routes/README.md) include both teams, 144 badge centres, 13,232 drying-yard steps, 224 door crossings, 84 bot visits and 220 shots matching the earlier results. A separate Coil Market test found an intervening player on the line to A8. The trial obstacles stay out of the game.
* [All-world checks](checks/README.md) cover 384 starts, 150 cover positions, 2,368 bot visits, 3,072 races and 22 walks. The 720 gate and 672 kiln observations and all 92,160 sight samples matched. All eight cold, lit and restored cycles passed. Six tile runs kept the same three postcards. A pre-existing scripted waypoint still causes one replan. The 6 mm adjustment remains a diagnostic input.
* [WebGL timing](timing.json) compares 2,160 frames per build at 800 × 450, alternating draw order and reversing browser load order. Five viewpoints cover three detail settings and two magnifications. Median synchronous completion rose from 2.9 to 3.0 ms, p95 from 5.6 to 6.0 ms. The return view had the largest paired median increase at 0.3 ms. This measures one Windows machine.
* [Clean startup](portable.json) used 1,315 indexed files. The [two local listeners](release.json) matched all 1,233 web files in the package and 1,141 HTTP assets per port. [Keyboard and emulated touch](live.json) restored Courtyard walk after reload. The [atlas](atlas.json) preserves 144 photo hashes. A second computer and physical phone remain untested.

## Reproduce

Use both builds on separate ports with Python, Playwright, Chrome, Pillow and Node. The example uses Pinwing on 7101 and Quillfire on 7200. The tile export and viewer check also work offline. See the three linked test reports for room and movement checks.

```powershell
$out = '.local-check/quillfire-review'
$old = 'http://127.0.0.1:7101'
$new = 'http://127.0.0.1:7200'
python -B game/qa/quillfire_views.py $old $new "$out/views"
python -B game/qa/quillfire_cost.py $old $new "$out/timing.json"
node game/qa/quillfire_tiles.mjs "$out/tiles"
python -B game/qa/quillfire_viewer.py --output "$out/gallery"
python -B game/qa/quillfire_routes.py verify game/verification/arda-worlds/quillfire/routes
```
