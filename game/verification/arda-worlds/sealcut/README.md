# Sealcut · The courier's letter

[Open the Armenian comparison](index.html) · [Play Coil Market](http://127.0.0.1:5081/?world=tokyo) · [Previous release](../reedwax/README.md)

A courier hides an unopened letter under a patched umbrella. The wax now carries a dark V with a deeper point and two broad ends. It echoes the winged marks on the wall. The folded paper, rain, blue patch, wings and scanner remain in place.

| [Reedwax](views/before-webgl-shelter-s-1.webp) | [Sealcut](views/after-webgl-shelter-s-1.webp) |
|---|---|
| ![Earlier wax on the envelope](views/before-webgl-shelter-s-1.webp) | ![New cut beneath the umbrella](views/after-webgl-shelter-s-1.webp) |

## Starting elsewhere

Use Git, .NET 10 SDK and Python 3.10 or later. From a clean copy of main run the following at the repository root. The offline check uses the Python standard library.

```powershell
python -B game/qa/sealcut_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -B game/qa/sealcut_smoke.py --url http://127.0.0.1:5081`. This also verifies the running catalog and the delivered [shelter script](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/tokyo/shelter.js). See the [Armenian handoff](../../../../context/START-HERE.md) for clone and update commands.

In **Explore world → Market walk**, leave the kitchen through the white lantern door. Turn down the rail and enter the umbrella yard. Look at the courier near the middle of the painted wall. Use 1× standing or 2× crouched to see the entire letter. At 2× standing, both builds crop most of the envelope below the screen.

The separate **Carry mail** story starts at the van. Try **07 → Down → Left → Wings → Post → Umbrellas** to deliver the letter. The [two recorded loops](story/tour.json) also check every wrong choice, the receipt, replay, zoom, reduced motion and exit. The [local game](live.json) repeated 43 steps using emulated touch on 5081 and 43 using keyboard on 5080. Both returned to the starting view.

## What to compare

Open [index.html](index.html) from the checkout. Drag the divider or use its arrow keys. The zoom button magnifies existing pixels. The stance selector in the first tab changes the in-game camera. [Browser checks](viewer.json) cover 246 pairs at four page widths.

* **Որմնանկարը** shows 96 comparisons. Both directions, heights and zoom settings are included. The kitchen and lantern control pictures match across all 32 pairs.
* **Մոտեցումը** covers the 34 gate views and the 90 walking views. [Both arms and the point](cut/README.md) are distinct in all 34 gate views, up from zero. On the recorded approach the count improves from 46 to 89 of 90. Select **Քայլ 475** to see the remaining smoothed frame. The [additional private test](tip/README.md) shows why a deeper notch alone does not resolve it.
* **Նամակը** compares 13 story stops in each of two layouts. The exact step order, camera states, labels and clearances match in both builds. The photographs can sample different moments in an animation.

## Access, visibility and performance

The [release manifest](release.json) records the previous commit, server, all 24 maps and one changed game file. The [clean launch](portable.json) covered 1,319 inputs and 1,237 packaged web assets. Both local ports served the expected 1,145 checked files. All 144 atlas hashes match and the three [current Coil Market photographs](plates.json) remain pixel-identical.

* [All-sector checks](checks/README.md) preserve 384 starts, 150 cover positions, 2,368 fixed bot trips, 22 walks and saved audio choices. Ambience and footsteps start silent. The six previously recorded pursuit contacts remain. Coil Market retained all nine cover positions and 160 contact-free visits.
* [At the wall](routes/README.md), both teams retained 200 successful shots, 32 stopped shots, 1,312 bot legs and 2,432 identical actor masks. Smoothed contrast counts changed by up to two pixels. The 260-face mural adds two triangles to the rendered scene. Collision geometry and game logic are unchanged.
* [Classic replay](checks/rooms.md) gives the same result per clock across both server builds crossed with both web trees. One live match recorded two active bots and 13 hits. The closest controlled schedule gave two and 15. The original intervals were not logged.

The [three-camera timing](timing.json) tests the gate, wall and return. Each mode compares 864 measured frames per publication and 864 frames of a duplicate Reedwax control, with both load orders, zooms and detail settings. Times are desktop Chrome milliseconds including completion of the draw.

| Mode | Median before → after | p95 before → after | Paired block change | Unchanged control |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 6.3 → 6.3 | 10.6 → 11.0 | +0.10 | −0.05 |
| WebGL 360 × 204 | 2.9 → 2.9 | 4.8 → 4.6 | 0.00 | −0.05 |
| Canvas 640 × 360 | 24.8 → 24.8 | 27.1 → 27.2 | 0.00 | 0.00 |

At the wall alone the 800-wide paired change was +0.225 ms and the control moved −0.175 ms. Canvas remains above a 16.7 ms frame budget. Physical phone performance and recognition in motion remain open.

## Repeating the comparisons

For new captures use a scratch checkout, Pillow, Playwright and Chrome. Supply the two isolated publication URLs as `--before` and `--after` to [sealcut_views.py](../../../qa/sealcut_views.py) and [sealcut_cut.py](../../../qa/sealcut_cut.py). The [tip comparison](../../../qa/sealcut_tip.py) needs only the final `--url`. Run [waxwing_tour_check.py](../../../qa/waxwing_tour_check.py) once per publication with separate output folders, then pass the two directories to [sealcut_tour.py](../../../qa/sealcut_tour.py). Rebuild the gallery data with [sealcut_viewer.py](../../../qa/sealcut_viewer.py). The [timing driver](../../../qa/sealcut_cost.py) accepts `capture` with both URLs or `verify` against the [archived blocks](timing.json.gz).

The [Salt Archive follow-up](salt/README.md) tests a short yield by the trailing bot. It resolves the 2,750 ms case but still leaves overlap on an earlier approach. No experimental braking is active in this release.
