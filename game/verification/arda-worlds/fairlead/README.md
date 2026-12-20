# Fairlead · Clearing the loft rail

Open the [Armenian viewer](index.html) from disk. Compare Cyan 5 at step 209, move the Salt Archive clock through 434 schedules, or switch between the near and far clinic views. The first tab uses the released server. The last two show experiments.

## What changed

On the way to the sailmaker’s loft at [Spindle Quay](http://127.0.0.1:5081/?world=cape-town), a bot drifting sideways needed longer to slow down than its forward speed suggested. [BotRoute.cs](../../../work/full-game/PrismYard.Server/BotRoute.cs) now uses the full speed to estimate forward drift on that approach. When the inside edge is at risk, the bot can release input if the projected stop under braking is reachable on foot and within 75 mm of the waypoint. The geometry, player movement, client assets and all map revisions stay the same.

On the 97 ms clock at phase 2, replace step 196 with 37, 38, 63 or 64 ms. At 38 and 63 the old route hit rail 40. Clearance at step 209 is now 78.156 and 65.741 mm respectively. The outer two traces match throughout. See the [48 frame pairs](views/README.md), [turn data](views/turn.js) and [braking calculation](../../../qa/fairlead_turn.py).

The [76,800 single replacements](sweep/README.md) cleared all 856 prior contacts with the rail. The 95, 96 and 97 ms clocks accounted for 108, 228 and 520 respectively. Arrival times and plans match Undertow. The main control stays at 20,839 ms. The previous 52 recoveries hold and 72 historical delays relative to Eyelet remain.

[Across all 24 worlds](regression/README.md), 2,368 fixed visits stayed clear and 384 pursuits retained the same six contacts. The checks include both teams, cover, sight lines, walks and opening races. [Browser checks](live.json) used keyboard and emulated touch. Physical phones remain untested. See the [release record](release.json), [published files](portable.json) and [viewer checks](viewer.json).

## Steering cost

The [local timing runs](timing.json.gz) used CPU 4 with alternating builds, eight processes per build. Each process warmed up four times and recorded 13 samples. These are medians of process medians in nanoseconds per steering call. No new steering allocations were observed.

| Schedule | Undertow | Fairlead |
|---|---:|---:|
| 60 Hz | 99.886 | 100.423 |
| 71 ms | 207.888 | 208.799 |
| 90 ms | 218.305 | 220.157 |
| 100 ms | 226.853 | 230.956 |
| 38 ms replacement | 213.544 | 219.418 |
| 63 ms replacement | 214.817 | 220.379 |

## Experiments

- [Salt Archive](salt/README.md) preserves the 5,608 entry controls. A single sideways input avoided a second contact on 1,736 restored visits. The earlier contact at step 47 remains. Test traffic and other aisles before changing steering.
- [Cerulean Lift](lift/README.md) compares the clinic lamp from both sides. [Chalk bands](lift/paint/README.md) on its two rails improved on painted posts in all 30 views, yet only six pixels stood out at long range in the narrow step 338 view. Keep these marks decorative.

## Starting elsewhere

Use the repository root on updated main with the .NET 10 SDK and Python 3.10 or newer. Publish to a fresh directory. The build check repeats the four photographed turns and seven prior controls.

```powershell
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/fairlead-repeat
python -B game/qa/fairlead_smoke.py --build .local-check/fairlead-repeat
python tools/run_local.py --port 5081
```

In a second terminal, `python -B game/qa/fairlead_smoke.py --url http://127.0.0.1:5081` checks the running health endpoint and catalog. The unchanged map numbers cannot identify the steering build. For the optional evidence checks below, install Pillow and Playwright in your Python environment.

```powershell
python -B -X utf8 game/qa/fairlead_sweep.py verify
python -B -X utf8 game/qa/fairlead_turn.py
python -B -X utf8 game/qa/fairlead_timing.py
python -B -X utf8 game/qa/fairlead_views.py verify
python -B -X utf8 game/qa/fairlead_salt.py verify
python -B -X utf8 game/qa/fairlead_paint.py verify
```

For new timings, publish Undertow (`435b502d`) and Fairlead separately and install psutil. Select an available CPU on the test machine.

```powershell
python -B -X utf8 game/qa/fairlead_timing.py .local-check/undertow-live .local-check/fairlead-live .local-check/fairlead-timing --core 4
```
