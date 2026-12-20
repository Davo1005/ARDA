# Windlass · The climb to Spindle Quay

[Watch Cyan 5](index.html) · [Play the route](http://127.0.0.1:5081/?world=cape-town) · [Switch computers](../../../../context/START-HERE.md)

Cyan 5 reaches the eastern sailmakers’ loft in **20,839 ms** on the 100 ms test clock, 345 ms sooner than [Eyelet](../eyelet/README.md#next-route). Both finish without a wall contact. An earlier build, Sailframe, was another 195 ms quicker but touched two walls. All three use the same 163 planned cells. The playable layout, artwork and human movement are unchanged.

## At the first turn

At step 203 the runner is already 178.50 mm toward the exit side of wall 40. Projecting the current velocity along the approach leaves 9.78 mm to the corner line after slowing. Eyelet also checks a parallel line just inside the wall and releases input immediately. In Windlass, [BotRoute](../../../work/full-game/PrismYard.Server/BotRoute.cs) allows the runner to keep moving at up to a quarter of walking input when a single sideways step joins parallel runs. The actual line must be clear, the offset greater than two arrival radii and the projected stop walkable with more than 3 mm of lateral clearance.

The [projection](traces/comparison.json) leaves 8.98 mm after step 204. After step 205 the offset is down to 95.62 mm, with only 1.58 mm of projected clearance. The next update brakes. Windlass selects the next leg on step 208. Eyelet waits until step 210. The nearest recorded gaps to wall 40 were 61.72 and 28.02 mm respectively.

A separate check protects turns marked for braking. When the bot could slow to its requested pace and still reach the corner in a 100 ms update, it reduces that request to a quarter. This accounts for time spent moving after deceleration. Simply delaying the first brake introduced new wall contacts in private tests. The published combination added none in the repeatable comparisons.

## Timing at the same locations

These [twelve crossings](traces/comparison.json) use the same axis, travel direction and minimum route cursor on each run. Times between two observations are linear estimates. Each record also includes the observed interval and the other coordinate. Arrival and step timestamps come directly from the simulation.

| Crossing | Time gained against Eyelet |
|---|---:|
| First corner, X = 11.8 | 147.88 ms |
| Turn exit, Z = 3.8 | 201.54 ms |
| Lower slope, Z = 6.4 | 34.46 ms |
| Platform, X = 18 | 136.31 ms |
| Stair approach, X = 21.4 | 344.98 ms |
| Stair entry, Z = 15.6 | 345.00 ms |

The first sample above the 3.2 m floor moved from 18,869 to 18,524 ms. At the same line on the stairs the runner is already eight updates ahead. The [paired photographs](views/README.md) show the first movement difference at step 204, the change of facing at 209 and the gap before the stairs at 420. The viewer uses 221 samples and reports distance to the nearest of the three marked walls, 40, 20 and 22.

## Verification and remaining cases

- [Eastern loft sweep](sweep/README.md) across 25,600 visits produced 40 earlier arrivals and no delays or wall contacts. Only C5 arrived earlier. Among the 25,560 ties, 4,242 changed only the final distance. Both headings were tested.
- Changing one interval in a separate set of 8,640 visits yielded 5,460 earlier, 3,056 tied and **124 later** by 344 or 345 ms. Contacts fell from 96 to 20. All remaining contacts were already present at wall 40. They occur on the 100 ms clock when step 199 changes to 16 ms and the 99 ms clock when step 209 changes to 70 ms, including corresponding phase offsets.
- [Steering measurements](sweep/comparison.json) showed a small CPU increase. Eastern 60 Hz medians ranged from 97.879 to 98.526 ns per call before and 98.959 to 99.830 ns after. No managed allocation was measured during steering. These local measurements exclude planning, movement and rendering.
- [Game checks](checks/README.md) covered both teams across 24 layouts, 2,368 fixed visits, 384 pursuits, 3,072 opening races, 2,211,840 sight decisions, 2,310 moving target checks and 31,708 previously recorded trials. The two Frostwheel return clocks still take 10,993 and 11,169 ms. All 22 guided walks and 98 saved states passed. Ambience and steps start off and respect independent saved preferences.
- [Local players](live.json) completed Market ramp, Stitched sail and Quay landing with keyboard and emulated touch, including resume and replay. Both [player ports](release.json) matched 1,145 served files each and all [24 sector revisions](atlas.json). A [fresh source launch](portable.json) used 1,319 tracked files and empty local data.

## Starting elsewhere

From a checkout of this revision, run the following with Python 3.10+ and the .NET 10 SDK.

```powershell
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/windlass-repeat
python -B game/qa/windlass_smoke.py --build .local-check/windlass-repeat
python -B game/qa/windlass_trace.py verify
python -B game/qa/windlass_sweep.py verify
```

The [smoke check](../../../qa/windlass_smoke.py) works offline without flags. A fresh build must reproduce all 483 frames. Add `--url http://127.0.0.1:5081` to compare the sector list with a running player. The revision list alone cannot distinguish the two server algorithms. The [viewer](index.html) opens locally without a server. The linked reports give the browser and CPU test requirements.

To capture a new pair use [windlass_trace.py](../../../qa/windlass_trace.py) with `before` and a separate Eyelet publication at `c632e90e`, then `after` and this publication. Both accept the same `--scratch` directory. The `seal` action updates the archived traces.

## Next comparison

Investigate [Amber 2 at Frostwheel](../runout/sweep/README.md) on the 100/63 clock at phase 5. Retain the 94/60 and 99/54 results. The [Windlass exceptions](sweep/README.md) give the input schedules for a separate wall 40 follow-up.
