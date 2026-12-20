# Nightpost · Paper birds over Coil Market

[Open the Armenian comparison](index.html) · [Play locally](http://127.0.0.1:5081/?world=tokyo) · [Previous release](../quilltip/README.md)

The machine opens the mail at the east end of the painted wall. In the west, printers hang six lanterns between two houses and fold their messages into birds. A courier shelters a sealed envelope under a patched umbrella between the two districts.

| Print houses in the west | Inspectors in the east |
|---|---|
| ![West before](views/before-webgl-lanterns-s-1.webp) | ![East before](views/before-webgl-drones-s-1.webp) |
| ![Three birds and six lamps](views/after-webgl-lanterns-s-1.webp) | ![Two scanners above open letters](views/after-webgl-drones-s-1.webp) |

## Starting elsewhere

Use Git, .NET 10 SDK and Python 3.10 or later. Follow the [Armenian handoff](../../../../context/START-HERE.md) for a first clone or an update. Run the following commands from the repository root. The quick check uses only the Python standard library.

```powershell
python -B game/qa/nightpost_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal, run `python -B game/qa/nightpost_smoke.py --url http://127.0.0.1:5081`. This compares the running catalog and [wall script](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/tokyo/shelter.js) with the verified files. The [clean launch](portable.json) used 1,319 tracked inputs. The [local release](release.json) matched all 1,237 packaged web assets and 1,145 HTTP responses on each port. Only Coil Market's map revision changed. All 144 [atlas photographs](atlas.json) kept their hashes.

## Finding the wall

In **Explore world → Market walk** leave the kitchen by the white lantern door. Follow the rail into the umbrella yard. The two eyes are on the right as you pass the gate. Continue past the courier to the paper birds. Stand at 1× and step back slightly to see the entire height. Near the courier, standing at 2× crops the letter in both builds. Crouching brings the letter back into view.

Open [index.html](index.html) from disk. Choose **Արևմուտք** or **Արևելք**, then **Երկուսը** to pull the divider over the artwork. The two wider positions are 36 cm behind the walking line. The [160 pairs](views/comparison.json) cover ten positions, four rendering settings and four height and zoom combinations. 120 pairs change, including all 32 wider comparisons. All 32 kitchen and lantern controls match.

The [small mark on the envelope](point/README.md) now has a deeper inner notch. At 360 × 204 it keeps a distinct tip in all 214 fixed samples and 91 of 102 nearby turns, up from 88. Both arms remain visible throughout. The viewer includes three improvements at 475, the unchanged straight view and the flat point at 474 with a slight turn.

The separate **Carry mail** route uses **07 → Down → Left → Wings → Post → Umbrellas**. The [story pictures](story/tour.json) show 13 stops at each width. The [local replays](live.json) recorded 43 choices on emulated touch and 43 with a keyboard, including wrong turns and exits. The [viewer test](viewer.json) checked 191 pairs at widths 320, 390, 760 and 1,280.

## Movement and visibility

* [Both teams](routes/README.md) retain the same 232 occupied-room shot outcomes, 90,688 moving sight tests and 1,312 bot legs. All 4,448 projected body footprints match. The wall changed the number of contrasting body pixels in 478 comparisons by −9 to +13. The identity of every visible rival stayed the same.
* [Across 24 worlds](checks/README.md) the tests covered 384 starts, 150 cover points, 2,368 fixed bot visits and 384 pursuits. Six existing pursuit contacts remain. All 22 walks and 10,572 rear-locker shots match. Ambience and footsteps start off and reload restores player choices. Live hit counts varied. [All 188 clock-controlled rooms](checks/rooms.md) matched.
* [Salt Archive](salt/README.md) has a private trial for a follower that brakes too late. Measuring projected distance along its heading cleared both stress grids. Starting one millisecond earlier can still bypass braking. The game continues to use the existing movement rules.

## Desktop timing

The wall grew from 260 to 396 source faces, adding 335 triangles to the measured scene. The [frame test](timing.json) uses the gate and both ends of the wall on the walking line, two zooms, two detail tiers and both load orders. Each entry covers 864 completed draws per build. A second copy of Quilltip serves as a control. All times are milliseconds.

| Mode | Median before → after | p95 before → after | Paired block change | Control |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 6.90 → 6.90 | 11.5 → 11.8 | 0.00 | −0.05 |
| WebGL 360 × 204 | 3.10 → 3.10 | 4.9 → 4.7 | +0.05 | 0.00 |
| Canvas 640 × 360 | 25.00 → 25.15 | 27.4 → 27.5 | +0.20 | +0.05 |

The largest paired increase on Canvas was +0.30 ms at the east scanner. The west side added +0.275 ms. Canvas remains over the 16.7 ms budget for 60 frames per second. The touch check used desktop emulation. Recognition, timing and heat on a physical phone remain open.

## Reproducing the study

Use an isolated checkout with Chrome, Playwright, Pillow, Python, Node and the .NET SDK. The [route](routes/README.md), [world](checks/README.md), [ink](point/README.md) and [braking](salt/README.md) notes cover their own harnesses. For new photos or timings, pass the isolated publication URLs to [nightpost_views.py](../../../qa/nightpost_views.py) with `views --before URL --after URL` and [nightpost_cost.py](../../../qa/nightpost_cost.py) with `capture --before URL --after URL`. Reuse [waxwing_tour_check.py](../../../qa/waxwing_tour_check.py) once per URL with different output folders. Pass the folder names to `nightpost_views.py tour --before DIR --after DIR`.

The following commands review the [captured blocks](timing.json.gz), picture hashes and viewer interactions. The last command rebuilds the offline gallery data and opens the local page at four widths.

```powershell
python -B game/qa/nightpost_cost.py verify
python -B game/qa/nightpost_views.py verify
python -B game/qa/nightpost_viewer.py
```
