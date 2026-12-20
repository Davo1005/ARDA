# Chalkline · The clinic and the crossing

Open the [Armenian viewer](index.html) from disk. Drag the line across the lamp, then try **4×** and highlight the changed paint. Switch to the second tab for the view through each player's eyes. The third tab compares two recorded paths at Salt Archive.

## Cerulean Lift

The porters' pale chalk now follows the west uprights and two rails on the [clinic lamp](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/lisbon/fanlight.js). The orange on the opposite side picks up the automated checkpoint's lock. These are surface marks. The frame keeps its 632 vertices, 310 faces and 604 triangles. The 72 changed faces use existing materials. The lamp signal is unchanged at eleven instants on both renderers.

[Street cameras](street/comparison.json) cover six ground positions, a low inspection of the base and two states of the raised signal, in WebGL and Canvas. The [moving views](lamp/README.md) add 48 image pairs with players. Yellow highlights in the viewer indicate an absolute difference of 32 or more in at least one RGB channel. At step 338 on 360 × 204 WebGL, Cyan 6 sees 553 such pixels and Amber 1 just six. Keep the bands decorative. The brightness difference alone cannot guarantee recognition.

[The native replay](routes.json) matches 27,519 positions, 94,668 clear segments and the recipients of all 224 nearby successful shots. Eight older interceptions in a separate set remain unchanged. Of 2,376 blocked lamp crossings, 1,150 still lack a visible marker intersecting the shot. All 5,824 depth masks match. With smoothing, up to four previously distinct actor pixels blend into the new background. No additional target disappears.

- [Gameplay and light](checks/README.md) cover both teams, 24 worlds, 150 cover positions, 22 walks, silent defaults, independent saved settings and unchanged server paths. Six existing contacts on pursuit routes remain.
- [Atlas](atlas.json) and [plate comparison](plates.json) cover 144 saved images and the three current local views. Only Signal relay needed a new photo. Its 138 changed pixels before WebP encoding sit inside the lamp bounds. The encoder also changes pixels outside those bounds.
- [Local release](release.json), [keyboard and emulated touch](live.json), [clean startup](portable.json) and [viewer checks](viewer.json) cover both player ports and layouts down to 320 px. No physical phone was tested.

## Local draw cost

[Measurements](timing.json) and [recorded blocks](timing.blocks.json.gz) include three ground views, two zooms, two detail settings and both page loading orders. A second Fairlead page provides the control. Each of the three pages drew 864 measured frames per mode in 144 blocks. The figures include synchronous pixel readback. Other local checks overlapped part of this run.

| Renderer | Median ms before → after | 95th percentile ms | Median paired change ms | Control change ms |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 4.6 → 4.7 | 8.9 → 9.4 | 0.00 | −0.05 |
| WebGL 360 × 204 | 2.3 → 2.3 | 7.3 → 7.5 | −0.05 | 0.00 |
| Canvas 640 × 360 | 21.9 → 21.9 | 29.5 → 29.4 | +0.05 | +0.05 |

## Salt Archive

[Both trials](salt/README.md) are private. At step 404 the recorded team members pass 3.489 m apart on the original route and 0.397 m apart with the lateral input. The first pilot introduced 35 delays in 725 traffic pairs. In a second run, withholding the correction unless a teammate already had a disjoint plan kept 430 earlier arrivals with no delays. Two existing close passes still lasted more sampled steps. Reverse planning order and measure separation throughout those two passes before changing live movement.

## Starting elsewhere

Use Git, Python 3.10+ and the .NET 10 SDK. Run from the repository root on the Chalkline revision.

```powershell
python -B game/qa/chalkline_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -B game/qa/chalkline_smoke.py --url http://127.0.0.1:5081`. The last check verifies live health, the 24 revisions and both changed assets. The [viewer](index.html) reads local files directly after checkout. For the optional checks below use Pillow, Playwright and Chrome.

```powershell
python -B -X utf8 game/qa/chalkline_lamp.py verify
python -B -X utf8 game/qa/chalkline_salt.py verify
python -B -X utf8 game/qa/chalkline_records.py
python -B -X utf8 game/qa/chalkline_viewer.py
```

For new comparisons use separate Release publications of Fairlead (`8870d619`) and Chalkline, with their web assets and separate local data. Node and the .NET 10 SDK are required for the route replay. Supply fresh output folders. Follow [signal and gameplay checks](checks/README.md) for the full comparison.

```powershell
python -B -X utf8 game/qa/chalkline_routes.py .local-check/fairlead-live .local-check/chalkline-live .local-check/repeat-routes
python -B -X utf8 game/qa/chalkline_street.py http://127.0.0.1:5081 http://127.0.0.1:7248 .local-check/repeat-street
python -B -X utf8 game/qa/chalkline_cost.py http://127.0.0.1:5081 http://127.0.0.1:7248 .local-check/repeat-cost.json
```

The last two commands assume the old game on 5081 and the new one on 7248 during comparison. After release both 5080 and 5081 run Chalkline locally.
