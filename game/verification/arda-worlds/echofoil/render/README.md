# Echofoil rendering checks

## Why Rosevault sometimes submitted 16 fewer draws

The [Turnleaf check](../../turnleaf/checks/README.md) sampled three tour cameras and two deck cameras after a 120 ms sleep. At that instant [a surface](../../../../work/full-game/PrismYard.Server/wwwroot/world-surfaces.js) can still use a procedural fallback shared with neighboring materials. The first driver page could also lose focus when a second page opened. The [new driver](../../../../qa/echofoil_draw.py) brings each page forward, verifies visibility and focus and waits for each material image's load listener after the game's conversion callback. It times out or fails on missing images. Game loading and renderer behavior remain unchanged.

[Recorded submissions](rosevault.json) include the five camera inputs, zoom and lighting settings, draw and range counts, normalized spans and frame digests. Both releases used the same cameras. Each release had four fresh unforced foreground visits, two controlled repeats and a third control to check whether draw count alone identifies the cause. Each sampled state covered 20 frames at 480×270 in Chrome. All eight ordinary visits finished loading all eight images in time. The test compared 760 frames in all, including the controlled states, against another renderer instance and the path without the multi-draw extension.

| Rosevault material state | WebGL draws | Ranges | Submitted vertices | Draws without extension |
| --- | ---: | ---: | ---: | ---: |
| Plank, rose and linen requests waiting | 641 | 1,844 | 3,069,420 | 1,532 |
| Rose released, plank and linen still waiting | 657 | 1,860 | 3,069,420 | 1,548 |
| All eight ready | 657 | 1,860 | 3,069,420 | 1,548 |
| Rose and walnut waiting | 641 | 1,850 | 3,067,884 | 1,536 |

Slots 245–249 represent plank, russet, linen, madder and indigo. They share strength 0.88, roughness 0.85 and specular 0.04. With the three images pending they share one limestone fallback. Loading `house-rose.jpg` changes the russet tile. [The renderer](../../../../work/full-game/PrismYard.Server/wwwroot/depot-renderer.js) splits one contiguous submission into slots 245, 246 and 247–249. The crossing and forward deck cameras each see this group at all four settings. Two additional calls across eight frames explain the 16-call difference. The exact triangle spans still match after coalescing adjacent ranges.

This reproduces both historical totals, including the fallback counts. The last row shows how another loading order can also yield 641 calls. The original run recorded no texture events, so its exact sequence remains unknown.

Both renderers share a tile cache within a comparison. Their pixels match at any one loading stage. Across stages the rose image changed 396 pixel samples and linen later changed 395 more. Fully loaded images matched across the two releases and every repeat. This is why the release gate checks actual image readiness in addition to equality of the paired pictures.

In the regular 1120×790 UI, three tours per release produced 32, 46 and 29 submissions respectively at the near post, crossing and far post. These frames have different dimensions and lenses from the static check. [Before](before-crossing.jpg) and [after](after-crossing.jpg) show the same crossing.

## Glaze Circuit and the lobby preview

The [Canvas measurements](glaze.json) follow first and repeat entries on fresh Chrome pages at 1120×790. Four ordinary pairs and four controlled pairs alternate release order and balance the reduced-motion setting. Every visit checked page focus, visibility, a fresh layout request and cleanup on exit. The measurements record running document animations, the registration and start of the inspection callback, long tasks and the lobby renderer's actual duration. Each visit stops the entry clock at the callback after drawing. No display latency estimate is included.

For controlled entries the browser holds the loaded lobby layout immediately after `arena.setArena` in [the lobby script](../../../../work/full-game/PrismYard.Server/wwwroot/assets/lobby-look/world-stage.js), then releases it when the inspection scene becomes ready. This aligns an expensive 1120×726 Canvas preview with the start of inspection. It reproduces a race independently of local network speed. The old preview ran on the main thread behind the open dialog. Echofoil defers the pending preview until the dialog closes and discards it if the selected world changes.

| Median milliseconds across four pairs | Ready to draw | Lobby work during that interval | First scene draw | Total to callback | Preview work after close |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ordinary first visit | 10.60 → 8.50 | 0.00 → 0.00 | 161.00 → 178.55 | 369.70 → 230.95 | 0.00 → 108.35 |
| Ordinary repeat | 9.80 → 9.85 | 0.00 → 0.00 | 61.80 → 73.20 | 81.55 → 94.20 | 0.00 → 0.00 |
| Controlled first visit | 217.40 → 11.90 | 212.85 → 0.00 | 157.15 → 194.20 | 389.35 → 219.75 | 0.00 → 180.65 |
| Controlled repeat | 9.05 → 9.55 | 0.00 → 0.00 | 74.35 → 76.60 | 93.85 → 96.05 | 0.00 → 0.00 |

Each cell shows Turnleaf → Echofoil. Timings overlap. The lobby work column measures time spent inside the preview renderer between the inspection scene becoming ready and its first draw. Preview work after close sums the thumbnail renders seen by the second animation callback on return. The two visits per page repeat the layout request. The controlled pause applies only to the first preview.

The change moves work to the return path. It removes a known source of delay during opening and leaves a cold preview to draw later if the lobby still needs it. Short ordinary tests can miss this race entirely. The historical long visit lacked these timestamps, so its precise cause remains unknown. Measure the first usable lobby frame and input latency after exit before attempting further changes.

The four ordinary first visits per build varied with the timing of the lobby preview. The first entry was faster by median, while ordinary repeat visits took 12.65 ms longer. In the controlled case, the inspection draw itself took 37.05 ms longer by median. The benefit came from shortening the wait before it started. The sample is too small to predict frame rates or typical device latency.

[Lobby checks](lobby.json) also exercised WebGL and Canvas independently. A resize to 940 px and two outfit changes during inspection produced one render at the new width after closing. Reopening in the same task left the pending preview deferred. The test held a completed Coil Market response, switched the selection to Rosevault, verified the abort signal and released the stale response. The preview remained hidden. A second selection rendered only the new sector. A simulated drawing exception hid the canvas, displayed the unavailable message and recovered on a fresh selection. These rapid changes use synthetic events on the real selection controls behind the modal.

## Replay

Use the repository root, Python 3.10+, Playwright and Chrome. The capture commands expect separate Turnleaf and Echofoil servers. Update the two URLs for the builds being compared. The last three commands verify the saved observations offline.

```powershell
python -B game/qa/echofoil_draw_rose.py before --url http://127.0.0.1:5081
python -B game/qa/echofoil_draw_rose.py after --url http://127.0.0.1:7332
python -B game/qa/echofoil_draw_rose.py seal
python -B game/qa/echofoil_draw_lobby.py --url http://127.0.0.1:7332
python -B game/qa/echofoil_draw_glaze.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7332
python -B game/qa/echofoil_draw_glaze.py seal
python -B game/qa/echofoil_draw_rose.py verify
python -B game/qa/echofoil_draw_lobby.py
python -B game/qa/echofoil_draw_glaze.py verify
```
