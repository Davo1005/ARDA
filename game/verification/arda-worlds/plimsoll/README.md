# Plimsoll · The growers’ water line

[Compare 259 pairs in Armenian](index.html) · [Explore Cloudbell Conservatory](http://127.0.0.1:5081/?world=cloudbell-conservatory) · [Previous release](../ripcord/README.md)

The AI relay has taken over the pumps. The growers marked the last safe fill level in gold. Under the stripe, a red float rides each water surface. The right tank is the first one to watch. Walk around the rack to see the same levels from the other side.

From **Explore world**, choose **Visit front line → Visit crossing → Visit outpost → Crew mark → 2×**. Switch to **Twin gauges** to follow the two needles. The [vent puzzle](story/README.md) brings you back to the glass if you choose **Two** at the wheel.

| View | Ripcord | Plimsoll |
|---|---|---|
| Water surfaces | [Before](views/before-webgl-face-s-2.webp) | [After](views/after-webgl-face-s-2.webp) |
| Opposite bank | [Before](views/before-narrow-rear-s-1.webp) | [After](views/after-narrow-rear-s-1.webp) |
| 320 px phone at 2× | [Before](glass/before-detail-320.jpg) | [After](glass/after-detail-320.jpg) |
| Wheel retry | [Before](story/before-pair-320.jpg) | [After](story/after-pair-320.jpg) |
| Frostwheel journal | [Before](layout/before-wheel-journal.jpg) | [After](layout/after-wheel-journal.jpg) |
| First turn after Send | [Before](controls/before-turn.jpg) | [After](controls/after-turn.jpg) |

The [fixed cameras](views/comparison.json) isolate the artwork. Across 192 pairs, 144 changed. Pressure spike and Twin gauges stayed identical. The [real 2× visits](glass/README.md) also show the new camera height. The [photo viewer](viewer.json) loaded all 518 pictures at four sizes. The 259 pairs include 34 story, 18 glass, ten layout and five control comparisons.

## Starting elsewhere

Install Git, the .NET 10 SDK and Python 3.10 or newer. Follow [the handoff](../../../../context/START-HERE.md) to clone or update the repository. From the root of this release run

```sh
python -B game/qa/plimsoll_smoke.py
python tools/run_local.py --port 5081
```

In another terminal in the same directory run

```sh
python -B game/qa/plimsoll_smoke.py --url http://127.0.0.1:5081
```

The standard library check verifies [the build](portable.json), [the release](release.json), [144 atlas photos](atlas.json), viewer and archived results. With a URL it checks health, all revisions and all six changed game files. Local accounts, credentials, databases and scheduled work stay on the original computer.

## Verification

A clean publish from 1,319 staged files matched the 1,237 packaged web files. On each player port we checked 1,145 HTTP assets and repeated the [story](live.json), [glass](glass/live.json), [layout](layout/live.json) and [movement and touch](controls/live.json) checks. Only Cloudbell changed map revision. A cached client can also have older copies of client.js, frontline-tour.js or yard.css.

[The six floats](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/cloudbell-conservatory/vent.js) add 30 faces and 120 vertices to one mesh. [Measurements](fit.json) show at least 16 mm clear below the gold stripe, 9.5 mm from the ticks and 36.5 mm from the reflection. The [raw atlas comparison](plates.json) found 1,561 changed pixels at Glass dome, two at Signal relay and none at Pressure spike. The first two current images were replaced.

[All 24 worlds](checks/README.md) preserved 384 starts, 150 cover positions and 2,368 fixed arrivals. Cloudbell matched 128 routes, 92,160 moving sight checks, 45,044 timing samples and 181,376 controlled shots. The 20 additional viewpoints kept their silhouettes. A half-covered WebGL edge sample changed by one green level. Independent live bot rooms varied in hit count. Sound and footsteps still start off and stored choices apply.

[The phone tests](layout/README.md) covered 1,488 layout pairs, 204 portrait pairs and 18 interactions. At 150% clue size the Market wheel journal with a message still scrolls by 37 px. [Walking and turning together](controls/README.md) after Send now follows the visible camera. All 196 direct skiff picks and 42 intentional misses per build passed. At 1× nearby targets still share touch space. The middle hit width reaches only 22.5 px on the smallest landscape test. Buttons, 2× and expanded view remain available. Chrome simulated phone input and safe areas. Physical device checks remain open.

## Rendering time

Milliseconds in local Chrome. Each build column shows median and p95 of 864 finished frames across the front, dome and rear views. The last two columns show paired block median changes, with a repeat of Ripcord for comparison.

| Renderer | Ripcord | Plimsoll | Paired change | Repeat change |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 3.50 / 5.20 | 3.40 / 5.30 | −0.050 | 0.000 |
| WebGL 360 × 204 | 1.50 / 2.30 | 1.50 / 2.30 | 0.000 | 0.000 |
| Canvas 640 × 360 | 18.60 / 21.40 | 18.70 / 21.50 | +0.050 | −0.050 |

[Timing](timing.json) · [Raw blocks](timing.json.gz). Repeat the saved checks with `python -B game/qa/plimsoll_views.py verify`, `python -B game/qa/plimsoll_cost.py verify` and the commands in each guide. Full browser runs use Chrome, Python Playwright and Pillow.

## Next sector

[Rescue watch in Kestrel Cableway](watch/README.md) shows the passenger’s lamp. The radio close-up crops it on three screens. A browser trial points to the existing alternate view. Kestrel remains unchanged in this release.
