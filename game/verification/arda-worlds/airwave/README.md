# Airwave · The binders’ radio mark

[Armenian comparison](index.html) · [Play Cinder Library](http://127.0.0.1:5081/?world=cinder-library) · [Nightpost](../nightpost/README.md)

The machine recorded four books. The binders hid the radio timetable in the fifth. From the north yard an open book now carries a transmitting aerial on a marbled sheet. Three gold stars and two folded corners frame the signal.

| Before | After |
|---|---|
| ![Original comb pattern from the yard](views/before-webgl-rack-s-1.webp) | ![Radio stamp on the north print](views/after-webgl-rack-s-1.webp) |
| ![Right approach before the stamp](views/before-webgl-wall-s-1.webp) | ![Right approach with the stamp](views/after-webgl-wall-s-1.webp) |

## Starting elsewhere

Follow [START-HERE.md](../../../../context/START-HERE.md) for a new clone or an update. Use Git, Python 3.10 or later and the .NET 10 SDK. At the repository root run the following. The quick check uses only the Python standard library.

```powershell
python -B game/qa/airwave_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -B game/qa/airwave_smoke.py --url http://127.0.0.1:5081`. This checks the running catalog and [printing court module](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/cinder-library/marbling.js). The [clean launch](portable.json) used 1,319 tracked inputs. The [local package](release.json) matched 1,237 web files and 1,145 HTTP responses per port. Only Cinder Library changed revision. All 144 [atlas images](atlas.json) kept their original hashes.

## What to look for

Select **Explore world → Visit Marbled Endpaper Court**. Pass the bath, walk between the two drying racks and look back from the north yard. Use 1× while standing to see the whole stamp. The bindery side still shows the back of the sheet. On the first rack, the two prints correspond to the two halves of the bath.

Open [index.html](index.html) from the checkout. Use **Երկուսը** and drag the divider. The [court comparisons](views/comparison.json) include ten positions, standing and crouching, 1× and 2×, two WebGL sizes, the small smoothed view and Canvas. All 96 northern views show a change. The 64 door, bath, paired print and reverse controls match pixel for pixel.

The [story replay](story/tour.json) covers **Find book five** and **Fold moth** in five configurations, with 34 recorded states in each. Select **Middle → Tilt glass → Fly → Three** to follow the moth. The viewer includes six stages per configuration and two additional motion frames. Full-page pictures can differ at the edges of the panel or during flight. The state comparisons check camera, choices, layout, exit and postcard where recorded. [Local keyboard and emulated touch](live.json) repeated the two selected runs. [All 192 pairs](viewer.json) loaded from disk at four widths.

## Preserving the paper and the game

* The [geometry check](ink.json) removes the inserted stamp from the vertex and face sequences and compares all 17,426 earlier vertices and 15,426 faces in order. The mark has 396 faces and 804 forward-facing triangles. Sampling its vertices, edge midpoints and triangle centres yields 3,996 points between 0.545 and 4.421 mm above the curved ink surface. Other meshes and materials stay unchanged.
* The [north rack tests](routes/README.md) sent every seat to the yard, back around the rack and out again. The 48 legs and 628 walking samples matched. All 216 shots kept their recipients or stops. There are still 72 stops through visible gaps, including eight at the seam. The original solid box covers these openings.
* Across 4,096 paired visibility checks, 152 depth masks changed at the north edge. The number of covered pixels changed in 114. The largest reduction on a clear shot was 0.372%. Every local pose retained visible rival pixels. All passing and shelf controls kept their previous coverage. The earlier lag between displayed and current feet at shelf 19 remains.
* [All 24 worlds](checks/README.md) retained their starts, 150 cover positions and 22 walks. All 2,368 fixed bot visits arrived without wall contact. The 384 pursuit arrivals include six earlier contacts. Ambience and footsteps start silent and reload restores saved settings.

## Frame times

The [desktop Chrome test](timing.json) compares the close view, left approach and distant return with two zooms and two detail settings. Each mode includes 864 completed frames per build in 144 blocks with both load orders. A second copy of Nightpost provides the control. Times are milliseconds.

| Mode | Median before → after | p95 before → after | Paired block change | Control |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 3.80 → 3.90 | 5.9 → 6.3 | +0.10 | 0.00 |
| WebGL 360 × 204 | 1.70 → 1.80 | 2.7 → 2.7 | +0.05 | 0.00 |
| Canvas 640 × 360 | 13.20 → 13.60 | 14.0 → 14.4 | +0.45 | 0.00 |

Canvas added 0.925 ms at the close view, 0.400 ms on approach and 0.325 ms at a distance. The close view is the first target for reducing overdraw. Phone performance, legibility and heat remain untested on physical hardware.

## Salt Archive

The [private replay](salt/README.md) traces the one-millisecond divergence to the first waypoint. A projected turn check improves separation at both starts. The earlier departure can finish 650 ms later and 84 of 180 new pairs per order still overlap. This experiment leaves all live steering code unchanged.

## Reproduction

Use a separate checkout for new captures with Python, Playwright, Pillow, Chrome, Node and the .NET SDK. The [global checks](checks/README.md), [routes](routes/README.md) and [Salt Archive](salt/README.md) give the separate server replay instructions. Use the two publication folders with [airwave_ink.mjs](../../../qa/airwave_ink.mjs). Supply both isolated URLs as `capture --before URL --after URL` to [airwave_views.py](../../../qa/airwave_views.py) and [airwave_cost.py](../../../qa/airwave_cost.py). Run [airwave_tour.py](../../../qa/airwave_tour.py) once per URL with output folders `WORK/story-before` and `WORK/story-after`. Then run the same script with `seal WORK`.

The following commands check the retained pictures and [timing blocks](timing.json.gz). The viewer test regenerates the local photo index and tests its controls.

```powershell
python -B game/qa/airwave_views.py verify
python -B game/qa/airwave_cost.py verify
python -B game/qa/airwave_viewer.py
```
