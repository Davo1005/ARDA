# Stitchrail · Two stars for the paper moth

[Armenian comparison](index.html) · [Play Cinder Library](http://127.0.0.1:5081/?world=cinder-library) · [Boundleaf](../boundleaf/README.md)

The binders leave two clues on the west drying rack. The fifth stitch is red, marking the book in which the crew hid the broadcast schedule. The two paper moths each carry a gold star above their wings. Count them before choosing the wings that can take the timetable past the machine.

| Before | After |
|---|---|
| ![Hanging sheets from the bath](views/before-webgl-west-s-1.webp) | ![Oak end boards and a single red stitch](views/after-webgl-west-s-1.webp) |
| ![Loose sheet and an open edge](views/before-webgl-moth-s-1.webp) | ![Gold star and folded moth](views/after-webgl-moth-s-1.webp) |
| ![Reverse of both prints](views/before-smooth-reverse-s-1.webp) | ![The binding from the other side](views/after-smooth-reverse-s-1.webp) |

## Starting elsewhere

Follow [START-HERE.md](../../../../context/START-HERE.md) for a fresh clone or update. Use Git, Python 3.10 or newer and the .NET 10 SDK. The first check needs only Python's standard library.

```powershell
python -B game/qa/stitchrail_smoke.py
python tools/run_local.py --port 5081
```

From a second terminal at the root run `python -B game/qa/stitchrail_smoke.py --url http://127.0.0.1:5081`. It checks the live catalog, [marbling module](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/cinder-library/marbling.js) and new [Index fault photo](../../../work/full-game/PrismYard.Server/wwwroot/assets/sector-atlas/10-machine-now.webp). The [clean run](portable.json) used 1,319 tracked inputs. The [package](release.json) covers 1,237 web assets and 1,145 HTTP responses on each port. Local profiles and saved preferences stay on the device.

## Look around the court

Choose **Explore world → Visit Marbled Endpaper Court**. From the bath turn toward the side-by-side prints. Stand a few steps back at 1× to see the whole frame. Look at the east end from the passage. On the far side the unprinted backs of both sheets hang between the same stars. Continue north and turn back to see the other rack and its radio stamp.

Open [index.html](index.html) from the checkout. Choose **Երկուսը** and drag the handle. **Մոտիկից** shows the right moth. **Հեռվից** shows both stars. The [court photographs](views/comparison.json) cover twelve cameras, four display modes, both heights and both zooms. Of 192 pairs, 183 changed. Nine tight north views match exactly. The [moth tour](story/tour.json) adds 32 pairs across five keyboard and touch configurations. The [player ports](live.json) repeated the same 34 states on each input path.

## Cover and sight

The [mesh comparison](fit.json) preserves every vertex and face of the original paper, pegs, radio stamp and bath. Thin inlays replace 52 small solids on the northern timber and fasteners. The western frame fills the existing 3.60 × 0.38 × 2.20 m volume at two tested torso heights. A scan across the full width and depth checks 15,680 one-millimetre bins per build in both directions. The 804 mm of open width on the west rack, including the 146 mm joint, closes at each height. Both racks give zero gaps in this scan.

| Marbling geometry | Vertices | Faces | Triangles |
|---|---:|---:|---:|
| Boundleaf | 19,762 | 16,300 | 32,608 |
| Northern inlays only | 19,554 | 16,040 | 32,088 |
| Stitchrail | 20,082 | 16,206 | 32,396 |

The [occupied rooms](routes/README.md) retain 192 hits and 240 stops. The western binding closes eight lines and its edges close 64. A shot through the centre can be blocked while a sleeve remains visible. On 16 previously stopped shots through the north ends, the visible oak moves about 3 mm inward. The server boundaries stay fixed.

* All 1,536 successful-shot views retain visible target pixels. At 4 mm outside the west rack's north edge, narrow WebGL shows 929 of the original 1,638 pixels. Sixteen west shots already blocked by the server lose their last visible fragment.
* All 96 bot legs arrive without wall contact. The 1,256 close steps remain clear. All 5,120 passing silhouettes and 704 shelf measurements match. The earlier delay near shelf 19 remains.
* The [24-world suite](checks/README.md) checks 384 starts, 150 cover positions, 22 walks and independent saved audio settings. Ambience and footsteps start muted. All 2,368 fixed visits arrived without wall contact. The 384 pursuit arrivals include six existing contacts.
* Of 144 [atlas photographs](atlas.json), only [Index fault](plates.json) changed. The rack is visible in the background. At 480 × 270, none of the 285 changed WebGL pixels or 178 changed Canvas pixels overlap the actor.

## Frame times

Desktop Chrome compared three [north views](north/timing.json) and three [west views](west/timing.json) against Boundleaf. An earlier [inlay-only test](inlay/timing.json) used the same northern cameras. Each row covers both zooms, two detail levels and 864 completed frames per build in 144 blocks. The control compares two copies of Boundleaf. Times are in milliseconds.

| Views | Mode | Median before → after | p95 before → after | Paired block change | Control |
|---|---|---:|---:|---:|---:|
| Inlay only | Canvas 640 × 360 | 13.80 → 13.40 | 15.20 → 14.40 | -0.3 | 0 |
| North | WebGL 800 × 450 | 3.40 → 3.30 | 5.70 → 5.70 | 0 | 0 |
| North | WebGL 360 × 204 | 1.50 → 1.45 | 2.60 → 2.50 | -0.05 | 0 |
| North | Canvas 640 × 360 | 13.80 → 13.30 | 14.70 → 14.40 | -0.25 | -0.05 |
| West | WebGL 800 × 450 | 2.70 → 3.00 | 4.40 → 4.80 | +0.2 | 0 |
| West | WebGL 360 × 204 | 1.20 → 1.20 | 2.00 → 1.80 | +0.05 | 0 |
| West | Canvas 640 × 360 | 7.00 → 7.70 | 11.20 → 12.10 | +0.65 | 0 |

The northern inlays alone saved 0.30 ms in Canvas. With the western additions in place, the north group still saved 0.25 ms. In west views Canvas took 0.65 ms more, most at the near turn (+0.825 ms). The final median on the west side was 7.7 ms. Test a simpler end panel at this turn if optimizing further. The phone-sized WebGL test used desktop Chrome. A physical phone remains untested.

## Salt Archive

The [private replay](salt/README.md) measured the two crossings separately. At a steady 1,400 ms departure, braking three steps earlier while keeping the release at 352 keeps the two bots 960.81 mm apart at their closest. A6 takes an extra 66.67 ms. All 1,202 paired schedules and 42 marker checks per order keep their earlier arrivals under the selective policy. Uneven updates still produce overlaps. Live steering is unchanged.

## Reproduction

Use separate publications of Boundleaf (`b4dda0a90`) and Stitchrail. The [global checks](checks/README.md), [room replays](routes/README.md) and [Salt Archive](salt/README.md) explain each capture. Use Python with Pillow and Playwright, Chrome, Node 22+ and the .NET 10 SDK.

The following commands verify the stored results. The last one rebuilds the offline viewer's local photo index and rechecks controls at four widths.

```powershell
node game/qa/stitchrail_fit.mjs .local-check/boundleaf-live .local-check/stitchrail-live
python -B game/qa/stitchrail_routes.py verify
python -B game/qa/stitchrail_salt.py verify
python -B game/qa/stitchrail_salt_limited.py verify
python -B game/qa/stitchrail_views.py verify
python -B game/qa/stitchrail_cost.py verify
python -B game/qa/stitchrail_viewer.py
```

To repeat the isolated test, run [stitchrail_fit.mjs](../../../qa/stitchrail_fit.mjs) with both publication paths and a third argument `pilot`. Save stdout as raw bytes in place of `marbling.js` in a separate Boundleaf source copy, then publish that copy. Use `capture --group inlay --before URL --after URL` with [stitchrail_cost.py](../../../qa/stitchrail_cost.py) for Boundleaf and that temporary server. For groups `north` and `west`, supply Boundleaf and Stitchrail instead. Use these last two URLs for [stitchrail_views.py](../../../qa/stitchrail_views.py) with `capture --before URL --after URL`. Run [stitchrail_tour.py](../../../qa/stitchrail_tour.py) once per URL into `WORK/story-before` and `WORK/story-after`, then with `seal WORK`.
