# Glaze Circuit lobby return

When Explore opens before the lobby can draw, the pending Glaze Circuit preview used to build the ordinary mesh a second time on exit. The Canvas lobby now uses the prepared mesh and static vertex buffer from the closing visit, with a fresh drawing surface, camera and depth buffers. The browser still renders every visible pixel at the original resolution. There is no extra background draw.

The handoff requires a ready, successful lobby visit, a queued preview with no renderer yet, the same ordinary scene, matching lighting, map revision and detail setting, and the matching tray mesh. A failed handoff takes the normal build path. Journal travel and WebGL do not use the handoff.

## Timing

[Raw observations and medians](timing.json) compare Echofoil and Foldsignal on one active Chrome tab at 1120×790. Each page entered and closed Explore twice. Four ordinary pairs and six controlled pairs alternated the release order. The controlled condition holds only the lobby preview after its layout loads and releases it as the inspection scene becomes ready. This repeats the race found in [Echofoil](../../echofoil/render/README.md). It does not delay the inspection request.

| Median milliseconds | Echofoil | Foldsignal |
| --- | ---: | ---: |
| Controlled entry | 217.50 | 215.95 |
| Close handler | 1.55 | 1.55 |
| First preview draw after closure | 181.00 | 29.20 |
| Time inside the software rasterizer | 36.25 | 28.25 |
| Rest of that preview draw | 144.75 | 0.90 |
| Close request to preview draw completion | 193.70 | 42.90 |
| Controlled immediate second entry | 97.45 | 112.35 |
| Ordinary first entry | 190.70 | 186.25 |
| Ordinary second entry | 87.85 | 81.25 |

All six controlled pairs had faster returns. The software raster remained 640×415 in a 1120×726 canvas. Most of the reduction came from avoiding repeated preparation outside the rasterizer. No lobby preview ran under the active inspection. The entry clock includes the callback after the first draw. These local CPU and callback timings overlap and exclude physical display latency. Ordinary visits can already have a prepared lobby by the time the player opens Explore. They do not all need a new preview on return.

In every controlled pair, the second entry took longer in Foldsignal despite the faster initial return. [A four-visit follow-up](repeat.json) separates tray geometry generation, preparing the software mesh and the raster draw. It includes four immediate pairs and two controls with a 160 ms pause before the second entry. The totals sum the durations of opening, closing the dialog and preview renders. They exclude time spent viewing the scene and waiting between visits.

| Immediate visit | Entry, ms | Tray generation, ms | Mesh setup, ms | Raster, ms |
| --- | ---: | ---: | ---: | ---: |
| First | 303.95 → 274.85 | 186.35 → 164.65 | 15.10 → 12.80 | 67.25 → 55.90 |
| Second | 150.05 → 143.50 | 56.05 → 51.55 | 7.90 → 13.75 | 65.50 → 53.25 |
| Third | 112.85 → 94.65 | 44.00 → 35.60 | 8.25 → 7.95 | 38.00 → 32.65 |
| Fourth | 119.55 → 92.80 | 39.85 → 35.70 | 7.95 → 5.65 | 49.35 → 31.00 |

Each cell shows median Echofoil → Foldsignal. In the separate follow-up, mean summed time over four immediate visits fell from 939.72 to 664.48 ms. The two delayed controls averaged 789.55 and 681.00 ms respectively. The second entry in those controls took 117.55 → 121.85 ms. The follow-up ran more slowly overall and gives mixed results for the second entry. Mesh setup time increased in both second-visit groups, then converged by the third immediate visit. That pattern is consistent with skipping one earlier mesh build. It cannot establish a single cause for all of the initial slowdown.

## Framing and cleanup

In [13 comparisons](views.json), 9,846,408 decoded RGBA pixels matched across the two releases, including [the original](before-glaze.png) and [the updated preview](after-glaze.png). The lobby camera and detail were unchanged. Each rendering path ran at a fixed lobby animation time after material loads. The controls included the following cases.

- Nine Canvas pairs covered ordinary exit, resize after travel and zoom, immediate close and reopen, a different detail tier, a different revision, a lighting mismatch, an injected mesh lookup failure, Fit leaves and Sow seeds. A temporary bare tray cannot replace the ordinary mesh.
- Four WebGL pairs checked ordinary exit, resize, immediate reopen and Fit leaves. An additional 20 lifecycle checks exercised both renderers, including resize and outfit changes, stale selection, aborted requests, a draw failure and recovery.
- Forced Chrome collection after normal exit found the static mesh and vertex buffer in the lobby only. The inspection canvas, depth and pixel buffers, tray function, weak map, original geometry wrapper and normal buffer were collectible. Selecting another sector released the mesh and data as well. This is an object lifetime check, separate from memory pressure on a phone.

## Repeat

Use Python, Playwright, Pillow and Chrome from the repository root. Serve the two packages separately and adjust the URLs as needed. Run timing while other heavy checks are idle. The final three commands read the archived evidence offline.

```powershell
python -B game/qa/foldsignal_draw_views.py before --url http://127.0.0.1:5081
python -B game/qa/foldsignal_draw_views.py after --url http://127.0.0.1:7343
python -B game/qa/foldsignal_draw_report.py seal
python -B game/qa/foldsignal_draw.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7343
python -B game/qa/foldsignal_draw.py seal
python -B game/qa/foldsignal_draw_repeat.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7343
python -B game/qa/foldsignal_draw_repeat.py seal
python -B game/qa/foldsignal_draw_report.py verify
python -B game/qa/foldsignal_draw_repeat.py verify
python -B game/qa/foldsignal_draw.py verify
```
