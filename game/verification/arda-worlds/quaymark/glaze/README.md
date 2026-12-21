# Glaze Circuit · Fit leaves and Sow seeds

In **Mend the bowl**, collect the shard and lacquer, check the stamp and choose **Fit leaves**. The repaired bowl contains soil. Choose **Sow seeds** to bring back the five shoots. The example below shows the original camera on both stages. Use the [paired photographs](../../seedrise/views/views.json) for the other angles.

| Seed tray | Sprouting bowl |
| --- | --- |
| [Before planting](../../seedrise/views/joined-webgl-repair-2-centre.webp) | [After planting](../../seedrise/views/grown-webgl-grow-2-centre.webp) |

## How the transition works

The [tray](../../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/seoul/seed-trays.js) identifies 40 shoot faces by object identity. Older plants on the rack have the same colours. The [renderer](../../../../work/full-game/PrismYard.Server/wwwroot/depot-renderer.js) records the shoot spans during the ordinary geometry build. At the first repair it copies the intervening ranges of each material in order. Removing the leaves also removes a shadow. The renderer checks shaded vertices beneath the leaves’ projected bounds and recalculates the light reaching them in the repaired scene.

The ordinary and repaired arrays contain 181,959 and 181,839 vertices. Comparing each to a full independent build gave identical position, colour, texture and normal data, plus all 67 batch descriptors. WebGL and Canvas share these arrays within one visit. The ordinary and repaired arrays use 8,006,196 and 8,000,916 bytes respectively. That excludes scene objects, browser overhead and GPU resources.

The [inspection](../../../../work/full-game/PrismYard.Server/wwwroot/arena.js) owns the prepared buffers. Combat does not request them. [Closing or failing to open the inspection](../../../../work/full-game/PrismYard.Server/wwwroot/client.js) clears both renderer references and the software copy. Loading a different world also releases the pair. The normal world models remain available to the game.

## Measurements

The [timing run](timing.json) compared Seedrise with the first Quaymark build on port 7290. One foreground tab at a time drew 24 alternating transitions per renderer and build. Each block includes a change to the other side of the tray at 1× or 2×. After four settling frames, 24 moving frames per block yielded 576 intervals per build. Values are browser callback intervals in milliseconds on this machine. Canvas ran with WebGL disabled.

| Renderer | Median first frame, Seedrise → Quaymark | First repair in the new tab | Median moving frame, Seedrise → Quaymark |
| --- | --- | ---: | --- |
| WebGL 360 × 204 | 257.85 → 17.55 | 44.1 | 17.60 → 17.60 |
| WebGL 800 × 450 | 194.40 → 17.50 | 56.2 | 17.60 → 17.60 |
| Canvas 640 × 360 | 193.20 → 27.10 | 44.3 | 20.45 → 20.40 |

The first repair still pays the cost of the compact copy and a new light lookup. Each later switch reuses those results. The median difference between paired moving blocks was within 0.025 ms in all three modes. These samples do not measure hardware display latency.

## Opening, closing and recovery

The [public route test](open.json) used the actual controls at 1120 × 790 in Chrome with reduced motion. Three successive visits per renderer began with the same lobby button. The first and last visits planted and returned to the start. The second exited directly from the bare tray. Measurements include waiting for the next browser callback after the handler, and a draw for each arrival.

| Operation | WebGL, Seedrise → Quaymark | Canvas, Seedrise → Quaymark |
| --- | --- | --- |
| First opening | 239.1 → 268.0 ms | 298.4 → 307.9 ms |
| First Fit leaves | 242.8 → 47.6 ms | 228.7 → 56.9 ms |
| First Sow seeds | 178.3 → 20.9 ms | 213.5 → 80.1 ms |
| Close directly from Seed tray | 149.8 → 17.0 ms | 17.3 → 16.8 ms |
| Second opening | 35.4 → 230.1 ms | 36.1 → 201.4 ms |
| Third opening | 35.7 → 210.7 ms | 197.4 → 201.3 ms |

**Remaining cost.** Reopening rebuilds the ordinary buffers because the last visit released them. Check a way to reuse the already displayed scene while the next visit prepares its first repair. Keep exits immediate and verify the memory checks again. The opening samples are individual visits, so cold browser and texture costs can vary.

After every exit the test forced garbage collection and checked weak references to the visit function and all four backing buffers. All six sets cleared. Injecting an error just after the inspection finished loading also cleared its renderer references on both paths. A separate [recovery run](checks.json) lost the WebGL context, switched to the repaired bowl in Canvas, restored WebGL there, planted and switched worlds. It then loaded the same world in combat mode. The three recovery frames matched their reference pictures and the visit buffers became collectible.

The [final build](final.json) on port 7291 repeated the independent geometry, context and image checks. Both builds matched 36 reference photographs in each of four passes, covering the ordinary bowl, repair, planting and a second repair. The builds shared all 253 measured inputs byte for byte, including the Glaze Circuit arena response, shader sources, textures, renderer and client. The later ferry wording change is outside those rendering inputs.

## Repeat

From the checkout root run `python -B game/qa/quaymark_glaze.py verify` to verify the [driver’s](../../../../qa/quaymark_glaze.py) records with Python, Pillow and Playwright installed. For fresh timings install Chrome and serve Seedrise and the new release separately. The command below replaces the measurements. If checking a single new build, use its URL for both new addresses.

```powershell
python -B game/qa/quaymark_glaze.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7290 --final http://127.0.0.1:7291
```
