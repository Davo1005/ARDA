# Filigree · the south face of the clinic lamp

[Հայերեն դիտիչ](index.html) · [Walk to the clinic](http://127.0.0.1:5081/?world=lisbon) · [Shots and routes](routes/README.md) · [Moving targets](lamp/README.md) · [24-world checks](checks/README.md)

The porters have joined two rails with a short blue enamel upright. Stand below the clinic stairs and look just inside the left post, above the brass rail. The gap used to look open even where the game already stopped a shot. The lamp still has its three older ties, signal glass and gold wayfinding marks. The [art change](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/lisbon/fanlight.js) adds six faces to the existing frame, taking it from 580 to 592 triangles. The collision box, movement code, weapon behaviour and route plans stay the same.

## Why 14 mm

The [width selector](index.html#gauge) shows the extra blocked lines marked by each width. It also reports the smallest distance from an intersection to an edge of the entry face, measured from both directions after the vertices are packed. The post is 168 mm tall and 6 mm deep. Eight widths were tested in isolation. The 14 mm option gave the largest minimum margin at 2.174 mm. The 16 mm option reached two more lines but its closest intersection was only 0.00145 mm from the edge.

The [first two camera paths](motion/trial.json) and [two additional paths](motion/across.json) use 61 positions each at 360 × 204. A pixel counts when any colour channel changes by at least 17 out of 255. The south approach lost the 8 mm version in eight Canvas frames and the 10 mm version in one. At 12 mm the upright still dropped out once along the clinic wall. At **14 mm** it registered on every exposed frame in both renderers.

| Path | Minimum Canvas pixels | Minimum WebGL pixels |
|---|---:|---:|
| From the stairs | 12 | 3 |
| Across the passage | 21 | 4 |
| Along the clinic wall | 10 | 11 |
| Return from the water | 0 | 0 |

On the last path the central shaft hides the upright throughout. Before and after frames match exactly. The [motion viewer](index.html#motion) shows lossless 160 × 112 crops that contain every changed pixel. The plotted counts scale to the maximum for the selected path and renderer. Use the last button to find the weakest visible frame. These measurements cover the sampled cameras and resolutions. Three changed pixels do not guarantee recognition during a match.

## What players can see and hit

* The frame marks **1,218 of 2,376** blocked segments, up from 1,174. Another 1,158 still cross a gap in the art. None of the 94,668 clear segments touch the frame. C5/A8 accounts for 34 of the 44 extra intersections at step 199 and steps 211–226 on both assignments. In four other cases the reverse shot reaches another obstruction first.
* The [room replay](routes/comparison.json) preserves all 3,768 successful recipients across 10,912 attempts. The 72 earlier hits and the 152 new controls show visible recipients throughout 1,792 measurements per equipment setting. Eight equipped measurements lose one pixel. Among the 704 views of already blocked lines, 166 equipped silhouettes shrink. The largest proportional loss is 10 to 7 pixels. No previously visible target disappears.
* All [11 signal instants](signal.json) match byte for byte in both renderers. The [24 photo pairs](views/comparison.json) cover the lamp from six street positions and six inspection cameras in each renderer. The [offline controls](viewer.json) passed at 1260 × 900 and 320 × 568.
* The [atlas replay](plates.json) changed three uncompressed pixels on Signal relay. WebP compression spread small differences across 21,642 pixels, of which three passed the same contrast threshold. We refreshed that [one plate](../../../work/full-game/PrismYard.Server/wwwroot/assets/sector-atlas/16-front-now.webp). Lift steps and Lift brake match. The [atlas](atlas.json) keeps the historical photos and uses Spoke and Filigree for the map revision columns.
* Across 24 worlds, all 2,368 fixed visits, 384 pursuits, 3,072 opening races and 2,211,840 moving sight decisions matched. The six existing pursuit contacts outside Cerulean Lift remain. Both teams completed the stairs, bypass and delivery routes. Ambience and footsteps start silent and the game respects saved settings.

## Timing and release

The [WebGL replay](timing.json) measured 2,160 completed draws per page at 800 × 450, covering five views, two zoom levels and three detail levels. The median was 6.7 ms in Spoke, 6.6 ms in the unchanged repeat and 6.6 ms in Filigree. The 95th percentiles were 11.7, 12.0 and 12.1 ms. Interleaved six-frame blocks shifted by +0.05 ms against Spoke, while the repeat shifted by −0.05 ms. The largest paired difference for one view was +0.10 ms on the return path. This is a local comparison with synchronous readback.

Only Cerulean Lift changed revision. After the atlas refresh, the [clean launch](portable.json) verified 1,319 tracked inputs and 1,237 web files. Each [installed port](release.json) served 1,145 checked assets. The [live walks](live.json) reached Market street, Bread counter and Delivery lane on keyboard and emulated touch and passed checkpoint resume, reload and replay.

## Repeat

From the checkout root use Python 3.10 or later. The first command checks the archive with the standard library. The second also checks the running release. The [route](routes/README.md), [actor](lamp/README.md) and [world](checks/README.md) reports give the other commands and dependencies.

```powershell
python -B game/qa/filigree_smoke.py
python -B game/qa/filigree_smoke.py --url http://127.0.0.1:5081
python -B game/qa/filigree_viewer.py
```

Use Chrome, Python Playwright and Pillow for browser tests. For fresh captures, start separate Spoke and Filigree servers with temporary account stores. Substitute their loopback origins below. Run the timing replay when the machine is otherwise idle.

```powershell
$a = 'http://127.0.0.1:7081'
$b = 'http://127.0.0.1:7082'
$d = '.local-check/filigree-repeat'
python -B game/qa/filigree_trial.py $a "$d/motion/trial.json"
python -B game/qa/filigree_across.py $a "$d/motion/across.json"
python -B game/qa/filigree_motion.py $a $b "$d/motion"
python -B game/qa/filigree_views.py $a $b "$d/views"
python -B game/qa/filigree_signal.py $a "$d/signal" --after $b
python -B game/qa/filigree_atlas.py $a $b "$d/plates.json"
python -B game/qa/filigree_cost.py $a $b "$d/timing.json"
```
