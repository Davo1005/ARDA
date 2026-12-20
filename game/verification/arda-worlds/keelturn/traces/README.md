# Keelturn · east loft turn replay

Both teams follow the same planned cells in Tideguard and Keelturn. At 60 Hz all 16 visits finish on one plan. The old 29 wall touches are gone. Arrival takes eight extra ticks for three seats, ten for seven, and eleven for six, an increase of 133–183 ms per visit.

## Two corners

Each publication runs the production planner and movement integrator. The visitor starts at a real spawn, has an empty occupancy list and heads for the eastern loft. Tick zero is the first movement step. Coordinates and yaw are recorded **after** each step. In `traces.c2.frames[1474]`, for example, `prev` and `cursor` span the steering decision, `target` is the current planned cell, and `vx0` and `vz0` are velocity on entry. The runner reads these fields without altering the player. The complete frame logs and all grid cells are in [before](before.json.gz) and [after](after.json.gz).

| C2 event | Tideguard | Keelturn |
|---|---:|---:|
| Turn east toward (23.2, 14.8) | 1468 | 1475 |
| Z velocity into the turn, m/s | −0.900 | −0.439 |
| Turn west toward (20, 19.2) | 1594 | 1604 |
| Z velocity into the turn, m/s | +0.899 | +0.466 |
| Last movement tick | 1657 | 1668 |

The two axes share one acceleration limit. The original visitor asked for full forward speed after changing direction, carrying a little of its previous velocity into the wall at ticks 1474 and 1600. Keelturn slows on approach and starts both new runs at a quarter of full input. Across the 16 tracks the smallest clearances on the affected runs are 12.45 mm at the south wall and 11.52 mm at the north wall, after allowing for the player radius.

## Variable movement intervals

Each edition runs 2,048 further trials. Both lofts, all 16 starts, movement-facing or fixed 1.27 rad heading, and four repeating lists of eight movement intervals from each possible starting phase are included. These are controlled tests. The room caps a single movement step at 100 ms.

All 2,048 arrivals keep the original cell sequences and need just one plan. All 1,024 west records match. Of the east visits, 928 finish later, by up to 400 ms. No visit adds a contact on a different wall.

| Interval schedule | Before contacts | After contacts |
|---|---:|---:|
| Near 60 Hz | 464 | 0 |
| Near 20 Hz | 604 | 0 |
| Short event bursts | 608 | 0 |
| Bursts reaching 100 ms | 928 | 128 |

The last schedule still sends C4, C6, A2 and A8 against stair rail 26 and east wall 22 in 64 visits. On C4, phase zero with movement-facing, the contacts occur on steps 602 and 627. A follow-up can vary the 71 and 100 ms steps independently while preserving the same cell sequence. See the [stress baseline](before-stress.json.gz) and [stress candidate](after-stress.json.gz) for raw contacts, including pre-step feet and step duration.

## Performance

[Four runs](bench.json.gz) use Tideguard, Keelturn, Keelturn and Tideguard in separate processes pinned to logical processor 4. Tiered compilation was off. Each process discarded four warm-up batches and measured 13 batches per loft with all 16 seats at 60 Hz. The table reports the two run medians per edition. Stopwatch readings include sampling overhead. Planning, steering and movement were timed separately. This measures a replay on one machine, outside the live room and renderer.

| Median per operation | Tideguard | Keelturn |
|---|---:|---:|
| East plan, µs | 528.7 / 526.2 | 529.8 / 526.1 |
| West plan, µs | 117.2 / 115.8 | 117.0 / 119.6 |
| East steering, ns | 65.49 / 65.81 | 72.30 / 72.04 |
| West steering, ns | 65.13 / 65.86 | 72.34 / 70.66 |
| East movement, ns | 1,386 / 1,375 | 1,403 / 1,380 |
| West movement, ns | 1,359 / 1,367 | 1,380 / 1,355 |

Steering took about 9 µs more over a whole east visit, including the extra ticks, and about 5 µs more in the west. No managed allocation was measured inside steering. The recorded allocations for planning were unchanged.

## Repeat

Use Python 3 with psutil, the .NET 10 SDK and both unpacked publications. From the repository root run the following commands. Select an available logical processor in place of 4 if needed. The final command works offline using the archived files.

```powershell
$qa = "game/qa/keelturn_traces.py"
$old = ".local-check/tideguard-trim"
$new = ".local-check/keelturn-live"
python -B $qa before $old
python -B $qa after $new
python -B $qa bench $old $new 4
python -B $qa seal .local-check/keelturn-traces/verified
python -B $qa verify game/verification/arda-worlds/keelturn/traces
```
