# Reedwax · The potters’ gate

[Compare the gate in Armenian](index.html) · [Play Coalclay](http://127.0.0.1:5081/?world=gyumri) · [Previous release](../loomshade/README.md)

The potters scored through a machine eye and stitched a broken sign back together in copper. Follow the pale arrow left toward the feather key. Coming back through the gate, follow the other arrow right toward the kiln.

| Toward the drying yard | Returning to the kiln |
|---|---|
| ![Left to the key](detail/after/webgl-turn-s-2x.webp) | ![Right to the bowl](detail/after/webgl-retrace-s-2x.webp) |

The two sides of the south gatehouse keep their position, height, enamel and gold rim. Their enlarged arrows, capped staples and interrupted blue eyes fit inside the original outlines. The only production edit is [thread-sign.js](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/gyumri/thread-sign.js). All 24 maps, 22 guided walks and 144 atlas photos are present. Only Coalclay changes revision.

## Starting elsewhere

On a clean checkout of main, run these commands at the repository root with Python 3.10+ and .NET 10 SDK. The first checks the committed evidence without third-party packages. The second starts the game.

```powershell
python -B game/qa/reedwax_smoke.py
python tools/run_local.py --port 5081
```

In another terminal run `python -B game/qa/reedwax_smoke.py --url http://127.0.0.1:5081`. This checks the running catalog and the gate script. The [Armenian handoff](../../../../context/START-HERE.md) includes clone and update instructions. The viewer opens directly from the checkout without a server. Select the stance and the in-game zoom first, then drag the divider or use its arrow keys. The 5× button magnifies the photos.

In **Explore world** approach the southern gate from the raised ramp and look at both ends of the wall. For the feather puzzle, follow the [kiln and tile sequence](../sunplume/README.md#how-to-play). The repaired tile still saves as **Sunbird tile**. The [local release](release.json) passed [a touch visit on 5081 and a keyboard visit on 5080](live.json). Both returned to the starting view.

## What changed on screen

* [Gate details](detail/README.md) cover two sides, two heights, two zoom levels and four rendering settings. At 360 × 204 the crouched approach to the yard shows 74 strong arrow pixels, up from 45. All 32 paired shots gained arrow and seam pixels.
* [The walk](views/visibility.json) compares 48 views. The signs change pixels in 29. The key, copper thread, kiln bowl and their first visible updates agree. All six [tile loops](story/tour.json) match across 180 stops and three downloaded cards. The [viewer check](viewer.json) opens all 160 photos at four page widths.
* [Shot and cover checks](routes/README.md) retain 220 shot outcomes, 936 grazing lines, 21,600 cover segments and 2,944 player masks. Smoothing changes the contrast count for six staged poses against the plates. The largest loss is nine of 7,647 pixels. No target disappears. Lowering the plates 16 cm would obstruct eight successful shots.
* [World checks](checks/README.md) cover both teams, bot pursuits, saved sound settings and access. Ambience and footsteps start silent. All 2,368 fixed bot trips finish without wall contact. The six previous pursuit contacts remain. Coalclay keeps Amber’s earlier median deck arrival of 0.70 s.
* [Gun Game controls](checks/rooms.md) reproduce both live bot impact counts, 16 and 3, by changing the update intervals. Replaying 46 schedules on all four combinations of server and artwork gives identical results per schedule. The original intervals were not fully recorded.

## Performance

Each row compares 864 frames per publication with an additional duplicate of Loomshade. Values in ms come from [three cameras](timing.json) on desktop Chrome. The p95 column reports the slow end of the measured distribution.

| Mode | Median before → after | p95 before → after | Paired block change |
|---|---:|---:|---:|
| WebGL 800 × 450 | 3.4 → 3.4 | 5.3 → 5.1 | 0.00 |
| WebGL 360 × 204 | 1.6 → 1.6 | 2.6 → 2.5 | 0.00 |
| Canvas 640 × 360 | 24.95 → 25.10 | 28.7 → 28.6 | +0.05 |

[Removing the signs one at a time](gate/README.md) confirms which one contributes to each camera. The order of the draws affects the measured deltas. Canvas still takes over 16.7 ms at the median. Physical phone timing and direction recognition remain open.

## Follow-up work

[Salt Archive](salt/README.md) now has two consecutive uneven steps in the crossing replay. Raising a forecast threshold to 500 mm clears 72 extra overlaps per order, with 72 left per order. The bot code stays unchanged. [Coil Market](wax/README.md) tests the small gold stamp on the courier's letter in private captures.

For full reproduction use the drivers linked in the individual reports. With Pillow, Playwright and Chrome installed, pass two isolated publication URLs as `--before` and `--after` to [reedwax_detail.py](../../../qa/reedwax_detail.py) and [reedwax_views.py](../../../qa/reedwax_views.py). Run [sunplume_tour.py](../../../qa/sunplume_tour.py) against each server with a separate output folder, then pass those folders to [reedwax_tour.py](../../../qa/reedwax_tour.py). [reedwax_viewer.py](../../../qa/reedwax_viewer.py) rebuilds the offline comparison data. Recapture in a scratch checkout to preserve the original measurements.
