# Glaze Circuit · Reopening the seed tray

Enter **Mend the bowl**, collect both materials and check the stamp. Choose **Fit leaves**. Exit while looking at the unsown bowl, open the same inspection and follow either route again. The next visit starts in the original standing pose. At the seed tray, save the [joined bowl](../../seedrise/story/after-webgl-1120-repair-2.png) and choose **Sow seeds** for the [planted bowl](../../seedrise/story/after-webgl-1120-grow-2.png).

## Repeated visits

[Public controls](timings.json) and the [additional WebGL run](repeat.json) used Chrome at 1120 × 790 with reduced motion. Each session had one initial opening, four reopens and a separate recovery after an injected failure. Two visits per session exited directly from the bare tray. Builds took turns going first. All intervals below are medians in milliseconds. The clock starts immediately before the click and runs through the next callback with a new drawing. A close needs no redraw.

| Renderer and build | Reopen | Fit leaves | Sow seeds | Close |
| --- | ---: | ---: | ---: | ---: |
| WebGL · Quaymark | 230.00 | 17.85 | 17.75 | 17.40 |
| WebGL · Raincurl | 76.90 | 18.10 | 18.00 | 17.15 |
| Canvas · Quaymark | 262.30 | 29.65 | 74.65 | 16.55 |
| Canvas · Raincurl | 123.40 | 31.45 | 89.25 | 16.55 |

There were 16 WebGL and eight Canvas reopens per build. Half continued to planting. One **Fit leaves** on WebGL took 125.4 ms. The second series recorded a maximum of 29.6 ms for the same action on reopens. Canvas planting has only four samples per build and merits further measurement. During the post-recovery crouch, turn and walk test, the slowest synchronous render calls in Raincurl took 0.7 ms in WebGL and 42.1 ms in Canvas. These measurements reflect a local browser session and do not include hardware display timing.

## Cold entry

[Six fresh pages](cold.json) per build and backend measured the initial Explore click in alternating order. WebGL medians were 198.45 and 198.10 ms. Canvas medians were 238.75 and 287.85 ms. Two Raincurl Canvas openings took 585.0 and 701.9 ms. Other project verification overlapped part of the measurements.

[Eight more Canvas pairs](canvas.json) measured both the opening and its first synchronous draw. Opening medians were 227.05 and 236.55 ms. First draws were 188.90 and 198.10 ms. In the [isolated eight-pair follow-up](isolated.json) the opening medians were 230.15 and 242.20 ms, and first draws were 192.50 and 202.25 ms. No isolated Raincurl opening exceeded 256.7 ms. The isolated readings suggest about 12 ms of extra work at the first Canvas opening. This cost remains a follow-up even though repeat openings improved.

## What survives a close

The [renderer](../../../../work/full-game/PrismYard.Server/wwwroot/depot-renderer.js) records one bit per static lighting sample plus the shared shade value while it builds the original tray. The bitset costs 12,248 bytes. The [inspection](../../../../work/full-game/PrismYard.Server/wwwroot/arena.js) reuses it only with the identical scene and map revision. When the ordinary scene remains bound to the same WebGL context, the visit rebuilds its CPU data without uploading the same ordinary scene again. The process runs at entry and schedules no background tasks. Repair still computes the shadow changes under the five missing leaves. Normal combat builds do not use this mask.

The [resource checks](checks.json) cover four successive reopens with the same 12 textures, no texture creation or deletion and no vertex or normal uploads over one megabyte. The fifth check followed a deliberately lost WebGL context, Canvas fallback, restoration and a complete rebind. Its counters include the intervening scene changes and restoration. All 144 regular images plus eight diagnostic frames matched the [original pictures](../../seedrise/views/views.json) pixel for pixel. Both meshes’ vertex and normal buffers matched independent full builds. The checks also compared batch descriptors, lighting and crew appearance.

The test forced garbage collection after 60 regular closes across both builds. Weak references to the visit function and both meshes’ four backing buffers cleared. Changing world, map revision or entering normal play discarded the saved bitset. In each session an error injected after scene load also released the visit and the next opening worked. The [journal journey](travel.json) left while looking at the bare tray and returned in the same magnified pose on both renderers. On each backend, the test saved postcards during the **Fit leaves** and **Sow seeds** clicks. All four matched the saved PNGs byte for byte.

## Repeat

From the repository root, run `python -B game/qa/raincurl_glaze.py verify` with Python, Pillow and Playwright installed. The [driver](../../../../qa/raincurl_glaze.py) checks the measurements, image hashes and release records offline. To replace the archive, serve Quaymark and Raincurl on separate ports, install Chrome and update these addresses. Run the second command while other timing and graphics tests are idle.

```powershell
python -B game/qa/raincurl_glaze.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7292
python -B game/qa/raincurl_glaze.py isolated --before http://127.0.0.1:5081 --after http://127.0.0.1:7292
python -B game/qa/raincurl_glaze.py verify
```
