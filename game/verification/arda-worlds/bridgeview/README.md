# Bridgeview · Two ways over the crossing

Open the [Armenian crossing guide](index.html) from a checkout. It runs offline. Choose a sector by its icon or name. **Առաջ** and **Հետադարձ** switch banks. Choose one of the seven photographs or use the left and right arrow keys on the thumbnails. The line beneath the photographs shows ground elevation along the crossing. The marker follows the selected position. **Հպում** and **Ստեղնաշար** compare the old and new layouts in the same sector.

For example, at Rosevault the outward route leads under the station clock. On the way back, look for the porter's cart. At Cloudbell Conservatory, watch the turbine with a missing blade on the way out, then keep the long greenhouse on the right as you return.

## Starting elsewhere

Use the [handoff](../../../../context/START-HERE.md) to clone or update `main`. Install Python 3.10+ and the .NET 10 SDK. Run these from the repository root.

~~~powershell
python -I -B game/qa/bridgeview_smoke.py
python tools/run_local.py --port 5081
~~~

In a second terminal, check the running server.

~~~powershell
python -I -B game/qa/bridgeview_smoke.py --url http://127.0.0.1:5081
~~~

The first check validates sources, evidence and images. The URL also checks health, all 24 map revisions and the served stylesheet. The browser replays require Chrome and Python Playwright. Photo checks use Pillow. The example addresses in the comparison reports refer to the two builds during testing. To compare them again, serve [Chartfold](https://github.com/Davo1005/ARDA/commit/eed8fe6a1c6f74787f6e7b441c4b7ad22cfe6864) and Bridgeview separately.

In [Breakwater](http://127.0.0.1:5081/?world=harbor), select **Explore world → Visit front line → Visit crossing**. Try **Other side**, then **Cover view → Water run → Back to route**. Reopen the journal, rotate the screen, close the journal and walk forward. The change is in the exploration controls. Routes, spawn positions, the three atlas angles, story decisions and sound defaults are unchanged.

## Results

| Test | Chartfold | Bridgeview |
| --- | ---: | ---: |
| [Median forward picture height at 320 × 568](touch/README.md) | 69 px | 202 px |
| [Touch checks passing across eight viewports, WebGL](touch/measurements.json) | 384 / 768 | 768 / 768 |
| [Keyboard movement guide visible at the crossing](keys/README.md) | 0 / 1,152 | 1,152 / 1,152 |
| [Keyboard guide visible at adjacent stops](keys/report.json) | 50 / 432 | 432 / 432 |

On the smallest portrait screen an open journal can leave just 62 px for the view. Closing it restores the full picture. The keyboard picture shrinks to make room for the movement guide. In all 96 sampled portrait WebGL views, the bridge occupied more visible pixels. Some side cover lies outside the picture, especially at 2×. Use 1× or **Cover view** to see the shelter. See [visibility samples and timing](checks/README.md) for the measurements. Touch tests used Chrome emulation.

The [regression report](checks/regression.json) covers 384 starts, 150 cover objects, 2,368 bot journeys and 22 walks. Crossing both ways in all sectors at three speeds produced 144 runs and 20,530 simulation steps. Ambient sound and footsteps start off and honour independent choices. The [build from tracked files](portable.json) and the two player ports passed verification. [Installed crossings](installed.json) and [story replays](live.json) use the local game.

## Reproducing the guide

The [capture script](../../../qa/bridgeview_walk.py) holds forward on the game's SoloCamera at 60 steps per second. It samples seven positions along each directed path and renders them in WebGL at 640 × 360 with a fixed scene time of 4.5 s. [The positions](walk/walk.json) include each sampled distance, height, heading and frame hash. The profile uses the real ramps and deck, with separate plotting scales for distance and height. The gallery also includes 48 paired screenshots, one phone and one desktop comparison per sector.

~~~powershell
python -B game/qa/bridgeview_walk.py --url http://127.0.0.1:5081
python -B game/qa/bridgeview_keys_check.py verify
python -B game/qa/bridgeview_touch_report.py verify
python -B game/qa/bridgeview_viewer.py
~~~

The walk capture writes to `.local-check/bridgeview-walk`. The [viewer check](viewer.json) decodes all 432 pictures offline at four widths and checks navigation, thumbnails and before/after selection. It refreshes its report in this directory.

## Next stops

The [neighboring stop survey](neighbours/survey.json) tests the current game at 320 × 568 and 568 × 320 with the journal closed. All 24 crossings fit in both orientations. On the short landscape screen the approach, shelter and far outpost still overflow in 72 of 72 visits. The movement hint and some controls fall below the visible area.

A [separate test tab](neighbours/trial/survey.json) copied the three crossing landscape rules and applied them when the district button was available. That restored all 72 hints and hit targets without changing the measured portrait picture heights. This trial has no effect in the installed game. Check side detours, all filters, rotation, long names, zoom and freshly saved cards before extending the rules to those stops.

| Breakwater at 568 × 320 | Installed | Trial in the test tab |
| --- | --- | --- |
| Water crew | [Current](neighbours/approach-568.jpg) | [Trial](neighbours/trial/approach-568.jpg) |
| Life ring locker | [Current](neighbours/cover-568.jpg) | [Trial](neighbours/trial/cover-568.jpg) |
| Charge bank | [Current](neighbours/outpost-568.jpg) | [Trial](neighbours/trial/outpost-568.jpg) |

~~~powershell
python -B game/qa/bridgeview_neighbours.py --url http://127.0.0.1:5081
python -B game/qa/bridgeview_neighbours.py --url http://127.0.0.1:5081 --trial
~~~
