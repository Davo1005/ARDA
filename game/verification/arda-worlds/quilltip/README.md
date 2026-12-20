# Quilltip · The courier's letter

[Open the Armenian comparison](index.html) · [Play Coil Market](http://127.0.0.1:5081/?world=tokyo) · [Previous release](../sealcut/README.md)

A courier hides an unopened letter under a patched umbrella. The lower edges of the dark V now taper into a deeper point on the wax. It echoes the winged marks on the wall. The folded paper, rain, blue patch, wings and scanner remain in place.

| [Sealcut](views/before-webgl-shelter-s-1.webp) | [Quilltip](views/after-webgl-shelter-s-1.webp) |
|---|---|
| ![Earlier wax on the envelope](views/before-webgl-shelter-s-1.webp) | ![New cut beneath the umbrella](views/after-webgl-shelter-s-1.webp) |

## Starting elsewhere

Use Git, .NET 10 SDK and Python 3.10 or later. From a clean copy of main run the following at the repository root. The offline check uses the Python standard library.

```powershell
python -B game/qa/quilltip_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -B game/qa/quilltip_smoke.py --url http://127.0.0.1:5081`. This also verifies the running catalog and the delivered [shelter script](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/tokyo/shelter.js). See the [Armenian handoff](../../../../context/START-HERE.md) for clone and update commands.

In **Explore world → Market walk**, leave the kitchen through the white lantern door. Turn down the rail and enter the umbrella yard. Look at the courier near the middle of the painted wall. Use 1× standing or 2× crouched to see the entire letter. At 2× standing, both builds crop most of the envelope below the screen.

The separate **Carry mail** story starts at the van. Try **07 → Down → Left → Wings → Post → Umbrellas** to deliver the letter. The [two recorded loops](story/tour.json) also check every wrong choice, the receipt, replay, zoom, reduced motion and exit. The [local game](live.json) repeated 43 steps using emulated touch on 5081 and 43 using keyboard on 5080. Both returned to the starting view.

## Comparing both directions

Open [index.html](index.html) from disk and move the divider with the pointer or arrow keys. The zoom button enlarges the captured pixels. Change the stance selector to compare the in-game cameras. The [viewer check](viewer.json) decodes all 672 pictures at four page widths.

* **Որմնանկարը** compares both directions, heights and zooms across four rendering modes. The ink changes 59 of the 96 views. All 32 kitchen and lantern pictures match.
* **Երթուղին** shows the [214 paired views](cut/README.md). Select the shortcuts for 475, 477 and the return at 83 to compare the ink diagrams. The point now stands apart in every recorded view, up from 211. [Small camera turns](tip/README.md) still flatten the point at 14 of 102 angles, down from 23. Both arms remain visible throughout.
* **Նամակը** records 13 stops on each of two screen sizes. The camera and choices match between releases. Rain and motion can differ between captures.

## Checks on the game

The [manifest](release.json) records the previous commit, assembly, map versions and one changed game file. The [clean launch](portable.json) used 1,319 tracked inputs and confirmed 24 worlds. Both local ports match the 1,145 checked HTTP assets. All 1,237 packaged web files agree with the source. The [three Coil Market cameras](plates.json) kept their original pictures. All 144 [atlas images](atlas.json) retain their hashes.

* [Across 24 worlds](checks/README.md) the two teams retained all 384 starts, 150 cover positions, 2,368 fixed visits and 22 walks. All 384 pursuits reached their destinations. Six existing contact cases remain. Background sound and footsteps started off. Reload restored the player's preferences.
* [Coil Market](routes/README.md) gained two triangles for a total of 125,219 in the test scene. All 232 shots, 90,688 moving sight tests and 1,312 bot legs match. A blocked line of fire can still leave part of a body in view. All 4,448 projected silhouettes match. Smoothing changed 22 contrast counts by one pixel each.
* [Controlled Classic matches](checks/rooms.md) gave the same result on each of 47 schedules across four server and web combinations. Live hits varied. All three bots used their devices in each of eight Classic and Gun Game samples.

## Frame times

The [desktop Chrome run](timing.json) covers the gate, wall and return with two zoom levels, two detail settings and both load orders. Each mode has 144 blocks of six measured frames per build. A third tab repeats Sealcut as a control. Times in milliseconds include draw completion. The paired column takes the median of block differences.

| Renderer | Median before → after | p95 before → after | Paired change | Control |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 6.35 → 6.10 | 10.1 → 10.2 | 0.00 | 0.00 |
| WebGL 360 × 204 | 2.80 → 2.80 | 4.6 → 4.3 | 0.00 | 0.00 |
| Canvas 640 × 360 | 24.70 → 24.70 | 27.1 → 27.0 | −0.05 | 0.00 |

The gate alone showed +0.15 ms on 800-wide WebGL while the wall showed −0.15 ms. Canvas remains above the 16.7 ms budget for 60 frames per second. The 320 px touch test ran on a desktop. Performance and recognition on a physical phone remain open.

## Repeating the comparisons

For a fresh capture use a scratch checkout, Python 3.10+, Chrome, Playwright and Pillow. Supply both isolated publications as `--before` and `--after` to [quilltip_views.py](../../../qa/quilltip_views.py), [quilltip_cut.py](../../../qa/quilltip_cut.py) and then [quilltip_tip.py](../../../qa/quilltip_tip.py). The last test checks the centre samples against the second test. Run [waxwing_tour_check.py](../../../qa/waxwing_tour_check.py) once per URL with separate output folders. Pass those directories to [quilltip_tour.py](../../../qa/quilltip_tour.py) and regenerate the gallery with [quilltip_viewer.py](../../../qa/quilltip_viewer.py). The [timing driver](../../../qa/quilltip_cost.py) accepts `capture` with both URLs or `verify` against the [archived blocks](timing.json.gz).

The [Salt Archive study](salt/README.md) compares braking and release times in a private replay. A longer stop clears the 1,700 ms reference turn. An early warning still leaves eight overlaps in 222 stressed arrivals per planning order. The movement code in the game is unchanged.
