# Typebar · A5 on the way to the Ink Junction deck

The Amber bot in the fifth seat starts at (6, 22). On Drydock, it touched the east edge of cover 51 once on every approach. On Typebar, **74 contacts became zero**. Both releases completed all 1,184 native visits in one plan each, using the same cells and arrival times. No wall or floor sweep clipped either axis in any of the 454,974 steps per release. All feet stayed grounded. The other 1,110 visits matched step for step, including inputs, heading, velocities and contact history.

## Why a clean stride registered a contact

The cover is centred on (4, 15). Its 3.1 × 1.2 m rectangle expands by 450 mm on each side for the player. The east boundary is exactly x = 6 from z = 16.05 to 13.95. At 60 Hz, Drydock's bot moved straight south at 6 m/s from z = 16.1 to z = 16.0 on tick 65. It got all the motion it requested. The inclusive `Arena.TouchesWall` test first became true at the end of the step and stayed true through tick 85. The counter increased once.

Typebar aims for x = 6.01 at the end of this straight run. The destination cell stays at (6, 13.2). The test recovers the aim by intersecting each recorded forward heading with the z = 13.2 plane on ticks 0 through 105. Steering first changes on tick 0. Across the entire 60 Hz visit the two paths differ by at most 9.992 mm horizontally, on tick 110. Their route cursors match at every step. The final tick is 365 for both, which means 366 movement steps or 6.100 seconds.

| A5 clearance beside cover 51 | Drydock | Typebar |
| --- | ---: | ---: |
| 60 Hz post-step centres, ticks 65–85 | 0 mm | 6.818–9.087 mm |
| Smallest physical sweep clearance, fixed rates | 0 mm | 6.818 mm |
| Smallest physical sweep clearance, irregular rates | 0 mm | 6.770 mm |
| Smallest gap on straight lines connecting samples | 0 mm | 6.761 mm |

For each step that intersects the expanded Z interval, the physical check evaluates the X sweep at the old Z, then the Z sweep at the new X. The second check clips the segment between the two centres to that interval. It includes crossings between observations. Tick 86 exits the interval. These measurements concern the collision footprint. Clothing and equipment can extend farther.

## Sampling and diagnostic controls

[Before](before.json.gz) and [after](after.json.gz) contain each of the 16 original visits at 60 Hz. For example, `traces["a5/frontline-deck"].frames[65]` contains the post-step position, elapsed milliseconds, input and velocities. Its `detail` contains the incoming position and both requested and wall-limited axis positions. The route from cell 16934 first aims towards cell 13920 at cursor 22. The stored `target` is the grid cell centre. The [comparison](comparison.json) reports the recovered steering aim separately.

Each seat ran with travel-facing and fixed 1.27 rad headings at 20, 30, 40, 50 and 60 Hz plus four irregular eight-step clocks at all eight starting phases. The rate logs store each calendar, route digest and a digest of the packed per-step input and movement data. The timing keys in `samples` are fixed-heading flag, Hz, schedule and phase. A zero rate selects an irregular clock. Ordinary 60 Hz captures are independently packed again to verify those digests, preserving negative zero.

The additional 444 **displaced starts** use a device step before planning from A5. They are separate from the native spawns. Displacements of −50, −25, −10, +10, +25 and +50 mm on X all produced identical records on both releases. None touched or clipped a wall. The closest case was +10 mm with only 0.323 mm of transverse clearance. This small existing margin warrants keeping nearby starts in future checks.

## CPU

[Four timing runs](bench.json.gz) use one logical processor with tiered compilation disabled, in baseline, candidate, candidate, baseline order. Each process warms up four times, then records 13 batches of the 16 seat visits for each cadence. The burst clock repeats 3, 71, 36, 100, 5, 43, 2 and 56 ms. The medians include timer overhead and exclude rendering and network traffic.

| Median per operation | Drydock, first / last | Typebar, middle two |
| --- | ---: | ---: |
| 60 Hz planning, µs | 32.16 / 31.61 | 31.35 / 32.69 |
| 60 Hz steering, ns | 84.18 / 82.76 | 87.89 / 88.57 |
| 60 Hz movement, ns | 972.67 / 946.80 | 956.14 / 960.02 |
| Burst steering, ns | 122.14 / 121.51 | 130.36 / 129.53 |

Across the two runs per release, mean steering cost rose about 2.8 µs per visit at 60 Hz and 1.9 µs on the burst clock. No managed allocations were measured in steering. Planning used the same 115,632 bytes per batch in both releases.

## Repeat

Use Python 3 with psutil and .NET 10 from the repository root. Select an available logical CPU instead of 4 if needed. The runner specializes the Icebound diagnostic in scratch space and compiles against each published server. Only the final command is needed to check the archived files offline.

```powershell
$q = 'game/qa/typebar_trace.py'
$a = '.local-check/drydock-final-live'
$b = '.local-check/typebar-live'
python -B $q before $a
python -B $q after $b
python -B $q inspect
python -B $q bench $a $b 4
python -B $q seal .local-check/typebar-trace/replay
python -B $q verify
```
