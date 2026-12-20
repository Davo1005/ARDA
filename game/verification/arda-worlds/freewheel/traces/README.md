# Replaying Frostwheel’s ledge turns

[Measurements](comparison.json) · [Paired photographs](../views/README.md) · [Offline viewer](../index.html) · [Replay driver](../../../../qa/freewheel_trace.py)

Run one bot at a time towards the other team's spawn. Use the fourth repeating schedule of 3, 71, 36, 100, 5, 43, 2 and 56 ms, starting with 3 ms. Step indices start at zero and refer to the completed movement. The following steering update selects the next target. A bot can cross the 75 mm arrival disk even if both recorded positions lie outside it.

| Runner | Corner | Typebar selects next target | Freewheel selects next target |
|---|---|---:|---:|
| Cyan 2 | First turn, before the ledge | 38 | 38 |
| Cyan 2 | Enter ledge at (−7.2, 8) | 158 | 152 |
| Cyan 2 | Leave ledge at (5.2, 8) | 222 | 214 |
| Cyan 2 | Turn at (5.2, 13.2) | 254 | 240 |
| Amber 2 | Approach from the other side | 100 | 96 |

C2 crosses the entry on step 151. Its feet begin 94.789 mm from the point and finish 110.171 mm away. The X then Z movement passes within 0.223 mm of the point. Taking that turn immediately changes the later approach. C2 finishes steps 213 and 239 **inside** the respective disks, 48.355 and 26.232 mm from their centres. The bot reaches the goal in 349 updates instead of 365. A2 needs 279 instead of 285.

The original route also crosses a disk at step 31. This corner has no qualifying ledge. It still takes the usual recovery. The [original missed turns](../../icebound/traces/README.md#c2-follow-up) explain why the investigation started later along the route.

## Coverage

* The two builds planned the same cells across 4,736 visits. These combine 64 routes, two facing settings, five fixed rates and all eight phases of four irregular schedules. All 640 fixed-rate trajectories match. All 64 trajectories that changed used the fourth schedule. Of those, 34 finished earlier and 30 tied. The new build recorded 2,696,848 movement steps with no wall contacts, clipped axes or airborne steps.
* Of 1,204 between-step encounters on the new build, 50 advanced immediately. The remaining encounters include ordinary corners and changes in grade. Every accepted turn passed the X then Z check and the independent straight-segment check. Each had a reachable corner and next cell on the same floor. Eight reverse approaches could not walk a single diagonal to the far end. A2 instead carries its lateral offset alongside the ledge and rejoins at the exit.
* For the additional 2,992 trials, vary the 100 ms interval from 90 to 100 ms and the last interval from 48 to 64 ms. Use both runners and all eight phases. Typebar clipped a floor edge in 19 C2 trials and lost footing in another 23 for 322 steps. Freewheel removed all 42 failures. All 471 accepted turns passed the same checks. As above, 209 A2 approaches needed the parallel path. The timings include 453 earlier arrivals, 2,507 ties and 32 later arrivals. The worst delay was 102 ms for A2 with 99 and 54 ms intervals. Keep this case when trying to reduce braking.

## CPU cost

The [timing file](bench.json.gz) contains two runs per publication in Typebar, Freewheel, Freewheel, Typebar order, pinned to logical CPU 4. These are local steering measurements. Rendering, networking and time spent planning are outside the steering timer.

| Schedule | Typebar mean per visit | Freewheel mean per visit | Difference |
|---|---:|---:|---:|
| 60 Hz | 69.964 µs | 72.212 µs | +2.248 µs |
| Fourth schedule | 40.133 µs | 41.256 µs | +1.123 µs |

Steering allocated zero managed bytes in the recorded runs. Planning allocated 487,520 bytes per batch on both builds.

## Repeat

From the repository root with Python 3.10+, psutil and the .NET 10 SDK, point the first two variables to the two published servers. Select an available processor for the timing pass. Only the last command is needed for offline verification of the archive.

```powershell
$a = '.local-check/typebar-live'
$b = '.local-check/freewheel-live'
$driver = 'game/qa/freewheel_trace.py'
python -B $driver before $a
python -B $driver after $b
python -B $driver bench $a $b 4
python -B $driver seal .local-check/freewheel-trace/replay
python -B $driver verify
```
