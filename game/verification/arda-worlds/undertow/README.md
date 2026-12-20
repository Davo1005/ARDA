# Undertow · Turning at the sail loft

[Armenian photo comparison](index.html) · [Workshop steps](loft/README.md) · [Arrival times](quay/README.md) · [24 worlds](regression/README.md) · [Private Salt Archive tests](routes/README.md)

On Spindle Quay's eastern ramp, watch Cyan 5 at step 217. With the 99 ms interval and a 33 ms step at 199, C5 is already turning past the rail. On Glasswing the bot still faces the observer. The new approach saves 344 ms on this visit. Both players see the same scene and the same entrance.

## What shipped

The only player change is in [BotRoute.cs](../../../work/full-game/PrismYard.Server/BotRoute.cs). When a bot approaches a single sideways step between parallel runs with enough momentum to overshoot, the old route could keep creeping from too far out. That exception now applies within five arrival radii (375 mm). Farther out the normal braking step takes effect. The test uses geometry and velocity on any map. It keeps the same target, route cells, movement physics and player controls.

- The [release sweep](quay/release.json) recovers **52 of 124** earlier delays. Two tighter limits introduced new delays and were rejected. The remaining 72 still arrive a cycle behind the historical reference.
- Across 25,600 single interval changes with a 99 or 100 ms second interval, 692 arrive 344 or 345 ms earlier. The other 24,908 retain their times. No visit hits the rail. The 8,640 narrower checks overlap this set.
- Of 25,600 neighbouring 97 and 98 ms visits, 48 improve by 343 ms and none take longer. The 520 earlier contacts at 97 ms remain. All 25,600 repeating visits, 2,048 standard visits, 3,456 historical variations and 20,554 fixed movement steps match. The main route takes 20,839 ms.
- Both teams retain access to both lofts, their cover, guided walks and interiors. The [world checks](regression/README.md) include 2,368 fixed visits with zero contact, 384 pursuits with the same six existing contacts, 2,211,840 sight decisions and all 22 walks. Ambience and footsteps start muted and follow the saved choices. [The local walk](live.json) includes keyboard and emulated touch. Physical phones were not tested.
- [Salt Archive](routes/README.md) stays a separate experiment. Its 16 photo pairs show a single braking update. They supplement the 32 pairs from Spindle Quay. The public A1 order and its existing contact at step 47 are unchanged.

## Starting elsewhere

Run from the repository root with Python 3.10+ and the .NET 10 SDK. A new checkout needs a fresh build to get the steering change. No map revision changed.

```powershell
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/undertow-repeat
python -B game/qa/undertow_smoke.py --build .local-check/undertow-repeat
python tools/run_local.py --port 5081
```

In a second terminal use `python -B game/qa/undertow_smoke.py --url http://127.0.0.1:5081` for the catalog and health checks. The [smoke test](../../../qa/undertow_smoke.py) works offline without arguments. The build option replays the four photographed visits, the four boundary visits below and 1,457 previously recorded C5 updates. The URL alone cannot tell two builds with identical maps apart. Open [Spindle Quay](http://127.0.0.1:5081/?world=cape-town) in the game or open [the comparison](index.html) directly from the checkout. Use the arrow keys to change steps. The [layout checks](viewer.json) cover all pairs at 1,280, 760 and 320 px.

The [release](release.json) compares against Glasswing `52822ca4`. Both local ports served the same executable and 1,145 HTTP assets. All 1,237 source web files matched the package. A [clean launch](portable.json) from 1,319 tracked files also reproduced all 24 sectors. Both published packages contain the same 3,097 web files including compressed versions.

## Time spent steering

[Sixteen processes](timing.json) on logical CPU 4 alternated build order over four groups. Each process warmed up for four rounds and measured thirteen. The table shows the median of eight process medians per edition in nanoseconds per steering call on the eastern approach. The first four rows cover all sixteen seats. The last two rows repeat older C5 contact controls. No measured steering call allocated managed memory. The timings vary in both directions and describe local CPU cost. The arrival savings above are simulated game time.

| Clock or control | Glasswing | Undertow |
|---|---:|---:|
| 60 Hz | 101.29 | 101.62 |
| 71 ms | 208.58 | 207.71 |
| 90 ms | 220.64 | 219.42 |
| 100 ms | 229.69 | 228.81 |
| 199 to 16 ms | 234.17 | 233.72 |
| 209 to 70 ms | 229.65 | 231.53 |

For fresh timings, use the [Keelson benchmark](../../../qa/keelson_sweep.py) with two publications and psutil. Set the module's WORK to a new scratch directory, call compile_timer for before and after, then bench with the two paths. Reverse the four-run order between groups. The smoke test recalculates the archived medians.

## Next contact to inspect

[Four native traces](boundary.json) narrow the 97 ms contact to the update after step 208. In starting phase 2, replace interval 196 (reference 198) with 37, 38, 63 or 64 ms. On step 209 the two middle visits reach Z 3.64995 at wall 40. The outer two stop safely. Keep both controls, the 20,839 ms main route and the newly recovered arrivals when testing a correction.
