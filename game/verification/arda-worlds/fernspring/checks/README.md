# Fernspring regression checks

The comparison uses the published Moonwake and Fernspring builds. [Regression results](regression.json) list both server hashes and Cloudbell revisions. These checks revisit existing paths and features. The new chapter has separate checks.

## Returning through the east gate

The original keyboard test can catch the inner pressure cabinet on the way between the east gate at (12, 3) and the centre of the seed hall. The cabinet reaches x = 10.235 m. The camera radius puts the collision stop at x = 10.685 m. Approaching at a fixed yaw, the keyboard controller rounds the movement to eight directions. A small difference in starting position can change the outcome.

The [heading sweep](steering.json) used both releases’ actual Explore cameras, whole-degree headings and a five-second limit per leg. The results matched across builds.

| Start → goal | Blocked at 30 Hz | Blocked at 60 Hz | Via (8, 3) |
| --- | ---: | ---: | ---: |
| East gate → centre | 0 / 360 | 0 / 360 | 0 / 720 |
| Centre → east gate | 36 / 360 | 44 / 360 | 0 / 720 |
| (12.19, 3.02) → centre | 4 / 360 | 16 / 360 | 0 / 720 |

Turning to face the goal also cleared the direct path. The browser test retains a direct attempt before steering around the cabinet via (8, 3). It records the actual start and where the camera stopped. These extra waypoints apply only to the test. The existing 22 guided walks still matched all 9,002 camera frames.

## Retained behaviour

* Both teams reached cover and crossed the ramps in all 24 worlds. All 2,368 bot visits matched. Summaries for 3,072 distinct starting assignments agreed, counting each world once.
* [Cloudbell movement](cloudbell.json) covers 45,044 samples, 128 door returns, 96 shelter returns and 41 bot patrol legs per side. Of 92,160 directional checks, 6,760 stayed clear and none changed. All 17,712 actor comparisons and both floor checks matched. The floor checks sampled 9,832 player locations and 15,953 grid points.
* Each edition produced 18 postcards per renderer in Rain Chain Court and the fern nursery, including the route to Fog chimes. Each exported image matched its own captured view. The tests checked captions, water moving through all three gaps, still water under reduced motion and both magnifications of each specimen.
* Free the vent retained 53 actions, including three retries, at each width. At 320 × 568 the scene gained 48 CSS pixels of height. The Overflow walk, independent Twin gauges and Roof vent views, 72 atlas controls per width, saved audio choices, silent ambience and footsteps at startup all passed.
* Four 90-second bot rooms per edition covered classic and gun-game. All 12 bots in each edition used a device. They landed 60 hits on bots in Moonwake and 67 in Fernspring. Independent simulations can yield different hit counts.

## Timings

[Six inspection cameras](inspection.json) at 1× and 2× produced 288 samples per build on 800 × 450 High. The median went from 5.5 to 5.8 ms and p95 from 8.8 to 8.7 ms.

[Match replay](replay.json) used the [Petal recording](../../petal/cloudbell-conservatory.json.gz) with its [capture proof](../../petal/performance.json). Actor IDs matched across all 142 frames. The 16 image checkpoints matched exactly for colour and actor coverage. Taking the median of three rounds per timestamp, the 130 timed frames had 0.8 ms p50 in both builds and p95 went from 2.31 to 2.30 ms. CPU wall time includes WebGL finish. Static GPU pass p95 in a separate diagnostic rose from 1.29 to 1.80 ms, within the observed variation on the load controls.

Chrome used a desktop Intel UHD Graphics 770. Touch was emulated. Timing includes scheduling variation and does not measure a physical phone or display latency.

## Reproduce

From the repository root, serve both isolated packages. Use the .NET 10 SDK, Python 3.10 or later with Playwright, Pillow and NumPy, Node and Chrome. Leave the graphics processor idle during the last two checks.

```powershell
./game/qa/fernspring_regression.ps1 -Before .local-check/moonwake-release -After .local-check/fernspring-release -Old http://127.0.0.1:5081 -New http://127.0.0.1:6898
```

The [runner](../../../../qa/fernspring_regression.ps1) serializes the individual commands. The original run overlapped independent checks and isolated the timings. The [postcard tests](../../../../qa/fernspring_regression_cards.py) and [steering test](../../../../qa/fernspring_regression_return.mjs) add controls for the cabinet. To regenerate the five reports from completed scratch data, run the [validator](../../../../qa/fernspring_regression.py).

```powershell
python -B game/qa/fernspring_regression.py .local-check/fernspring-regression .local-check/fernspring-regression/verified
```
