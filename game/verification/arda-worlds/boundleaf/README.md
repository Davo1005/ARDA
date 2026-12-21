# Boundleaf · Five diamonds on a strip of book cloth

[Armenian comparison](index.html) · [Play Cinder Library](http://127.0.0.1:5081/?world=cinder-library) · [Airwave](../airwave/README.md)

The binders hid the radio timetable in the fifth book. A red cloth strip with five gold diamonds now holds the centre of the drying rack. Oak panels with bronze fasteners cover its ends. Where a shot used to stop in apparently empty space, players can now see the cloth or wood.

| Before | After |
|---|---|
| ![Open seam seen from the yard](views/before-webgl-rack-s-1.webp) | ![Five diamonds beside the radio stamp](views/after-webgl-rack-s-1.webp) |
| ![Narrow post from the bindery](views/before-webgl-post-s-1.webp) | ![Depth of the oak end seen from the bindery](views/after-webgl-post-s-1.webp) |

## Starting elsewhere

Follow [START-HERE.md](../../../../context/START-HERE.md) for a new clone or an update. Use Git, Python 3.10 or later and the .NET 10 SDK. At the repository root run the following. The quick check uses only the Python standard library.

```powershell
python -B game/qa/boundleaf_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -B game/qa/boundleaf_smoke.py --url http://127.0.0.1:5081`. This checks the running catalog and [printing court module](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/cinder-library/marbling.js). The [clean launch](portable.json) used 1,319 tracked inputs. The [local package](release.json) matched 1,237 web files and 1,145 HTTP responses per port. Only Cinder Library changed revision. All 144 [atlas images](atlas.json) kept their original hashes.

## What to look for

Select **Explore world → Visit Marbled Endpaper Court**. Pass between the two racks. Look south from the north yard while standing at 1×. Count the gold diamonds beside the printed radio mark. Circle the eastern end to see the depth of the oak and the reverse of the sheet. The [comparison](index.html) works from a local checkout. Select **Երկուսը** and drag the divider. Use **Մոտիկից** for the stitching and **Հեռվից** for the approach.

The [192 pairs](views/comparison.json) cover twelve positions, two heights, two zooms and four renderer settings. The earlier papers are intact. In eight 2× views of the west sheets and two close Canvas views of the stamp all pixels match. At 1× the new end enters the right edge of the west view. The [moth tour](story/tour.json) adds 32 photo pairs across five keyboard and touch configurations. Both [player ports](live.json) replayed the 34 states successfully.

## Cover and sight

The [model comparison](fit.json) removes each addition separately. The original 15,822 faces and 19,022 vertices remain in order. All 478 new faces use existing materials and fit inside the 3.50 × 0.36 × 2.20 m volume. The [room](routes/README.md) gives 120 stopped shots and 96 hits in every complete build. The table shows how many of those lines actually touch visible geometry in each model.

| North rack artwork | Stops with a visible surface | Hits with a clear line | Clear walking samples |
|---|---:|---:|---:|
| Original | 48 | 96 | 628 |
| Centre cloth only | 56 | 96 | 628 |
| Oak ends only | 112 | 96 | 628 |
| Both | 120 | 96 | 628 |

The 216 tests include eight repeated centre lines. All 768 rendered views of successful shots retain at least 746 contrasting rival pixels. At 4 mm outside the north edge, the worst case drops from 7,132 to 4,097 pixels. The end boards hide the last visible fragments in 128 views of stopped shots. All 1,664 passing masks and 704 shelf controls match. The earlier 150 mm presentation lag at shelf 19 remains. All 48 bot legs arrived without contact.

The [edge and seam scan](routes/comparison.json) found 3,188 fewer holes across 8,648 interior lines. All 5,760 exterior lines stayed open. A [second scan](span.json) sampled the whole width and depth at standing and crouching torso heights. Each ray crosses a 1 mm bin at its centre and is checked in both directions. The north rack has zero openings across 7,720 bins. The west rack has 804 mm of open width at each height, including a 146 mm centre gap. Its open depth is 206 mm standing and 197 mm crouched. These are geometric observations. Confirm the west rack in an occupied room before changing its art.

[All 24 worlds](checks/README.md) retained 384 starts, 150 cover positions and 22 walks. All 2,368 fixed bot visits arrived without touching walls. The 384 pursuit arrivals include six existing contacts. Ambience and footsteps start muted and saved settings survive reloading.

## Frame times

[Desktop Chrome](timing.json) sampled the front, back and yard entry in both zooms and two detail settings. Each mode includes 864 completed frames per build in 144 paired blocks. A second Airwave instance provides the control. Times are in milliseconds.

| Mode | Median before → after | p95 before → after | Paired block change | Control |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 3.30 → 3.40 | 5.4 → 5.6 | +0.10 | −0.05 |
| WebGL 360 × 204 | 1.40 → 1.50 | 2.6 → 3.1 | +0.05 | 0.00 |
| Canvas 640 × 360 | 12.70 → 13.70 | 13.8 → 14.7 | +0.925 | +0.05 |

Canvas added 0.70 ms from the yard, 1.025 ms from the reverse and 1.00 ms at the entry. Test fewer hidden surfaces at the oak ends before adding another frame. A physical phone remains untested.

## Salt Archive

The [private replay](salt/README.md) compares three earlier warnings against the previous turn check. An extra 60 mm of allowance around a shared waypoint keeps the two 95 ms cases above 1,097 mm and clears 1,202 paired schedules per order. At the 1,400 ms departure it still allows two overlaps and delays A6 by 650 ms. Live steering remains unchanged.

## Reproduction

Use a separate checkout for new captures with Python, Playwright, Pillow, Chrome, Node and the .NET SDK. The [global checks](checks/README.md), [routes](routes/README.md) and [Salt Archive](salt/README.md) give the separate server replay instructions. Run the [fit comparison](../../../qa/boundleaf_fit.mjs) with the Airwave and Boundleaf publication folders in that order. The [span check](../../../qa/boundleaf_span.mjs) takes just the new publication. Supply both isolated URLs as `capture --before URL --after URL` to [boundleaf_views.py](../../../qa/boundleaf_views.py) and [boundleaf_cost.py](../../../qa/boundleaf_cost.py). Run [boundleaf_tour.py](../../../qa/boundleaf_tour.py) once per URL with output folders `WORK/story-before` and `WORK/story-after`. Then run the same script with `seal WORK`.

The following commands check the retained pictures and [timing blocks](timing.json.gz). The viewer test regenerates the local photo index and tests its controls.

```powershell
python -B game/qa/boundleaf_views.py verify
python -B game/qa/boundleaf_cost.py verify
python -B game/qa/boundleaf_viewer.py
```
