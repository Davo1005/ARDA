# Caprail · the aisle behind the stair rail

[Interactive comparison](../index.html) · [Measurements](comparison.json) · [Photographs](../views/README.md) · [Replay driver](../../../../qa/caprail_trace.py)

At the end of the aisle a runner could still be sliding east while facing north. The problem appeared when the last step on the approach was unusually short. For Cyan 4 the planned corner lies at (23.2, 14.8). The east wall stops the runner at x = 23.31. In the [16 ms recording](before-16.json.gz), step 625 ends 44.309 mm **short** of the corner with an eastward speed of 2.249 m/s. In the [36 ms recording](before-36.json.gz) the remaining distance is 5.318 mm and the eastward speed is 1.650 m/s. Both positions are already inside the 75 mm turning radius. On Sailframe the last part of step 627 runs into wall 22, losing 54.679 and 34.012 mm respectively.

At step 626 Caprail applies the normal brake by setting forward and sideways input to zero for that 36 ms update. [After the 16 ms approach](after-16.json.gz) Cyan 4 slows to 0.090 m/s. [After the 36 ms approach](after-36.json.gz) it stops. In both cases it resumes walking on step 627. Cyan 4 and Amber 2 keep their original arrival times. Cyan 6 arrives 257 ms earlier on both clocks.

Changing all 71 ms intervals to 90 ms also catches the preceding turns. At step 529 Cyan 4 clips the stair rail by 43.099 mm. At 537 the south wall takes 78.838 mm off its travel. At 547 the east wall takes 29.329 mm. Amber 2 hits those walls at steps 281, 289 and 299. On Caprail, Cyan 4 starts braking at 526. By 527 the runner has come to a stop, and at 528 it turns south. The [before](before-90.json.gz) and [after](after-90.json.gz) tapes show the positions and inputs through all three turns.

## Replaying the lengths of the steps

The original [Bluewake tape](../../breakwater/traces/before-stress.json.gz) fixes which input to change for both servers. In the fourth schedule each cycle lasts 316 ms, in steps of 3, 71, 36, 100, 5, 43, 2 and 56 ms. The baseline is Sailframe. Each visitor runs alone under the published server's planning and movement code. An online match may use different step lengths.

* The [2,048 main visits](after-stress.json.gz) combine both lofts, 16 seats, two headings and eight starting phases of each of four schedules. Across 1,370,110 steps, all 2,048 visits retained their original arrival clocks and plans. All recorded results matched, including the final position error, elapsed time and the absence of contacts. The [fixed-rate receipts](regular.json) also match all 20,554 eastern movement samples in the [60 Hz control](../../keelturn/traces/after.json.gz), including each native input.
* The [Sailframe](before-vary.json.gz) and [Caprail](after-vary.json.gz) variations repeat Bluewake’s 64 affected approaches. They combine six replacement windows with nine possible durations including unchanged controls. The one-step trials before wall 22 change zero-based steps 625, 593, 329 and 329 in phase zero for C4, C6, A2 and A8. The same indices apply even if the new build clears a wall sooner.
* The [old](before-all90.json.gz) and [new](after-all90.json.gz) all-seat runs expand the 90 ms schedule to 512 visits. Sixty-four of them repeat cases already in the variations. All 256 west visits matched completely. All 256 eastern visits previously touched wall 22. Of those, 112 also touched the rail and 170 the south wall. Caprail avoided all 538 contacts. Each eastern visit took 5–335 ms longer. A full extra cycle of this clock is 335 ms.

## Variations

The 3,456 visits retained all planned cells. Sailframe recorded 906 contacts across 532 visits. The stair rail accounted for 198 contacts, the south wall for 240 and the east wall for 468. Caprail cleared all three obstacles in every visit. Arrival times were equal in 3,106 visits, earlier in 74 and later in 276. The largest delay was 335 ms.

Each row below covers 64 paired visits. `second71` replaces only the 71 ms step ahead of the second original contact. `whole71` replaces every 71 ms step.

| Window | New ms | Old 26 | Old 20 | Old 22 | New 26 | New 20 | New 22 | Later |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| whole71 | 90 | 62 | 64 | 64 | 0 | 0 | 0 | 64 |
| second71 | 16 | 0 | 0 | 64 | 0 | 0 | 0 | 0 |
| second71 | 36 | 0 | 0 | 64 | 0 | 0 | 0 | 0 |

## Phase-zero runs

The four runners face the direction of travel on each of the three detailed schedules. In each recorded frame `tick` starts at zero, `ms` precedes movement and `dt` gives its length. Add `ms` and `dt` for the clock at the displayed position. The check integrates both requested displacements independently using the heading, input, previous velocity and acceleration limit. It compares each with the actual X then Z movement and the visitor’s wall counter.

Arrival times are in milliseconds. The final three columns give the closest distance in millimetres on Caprail to the stair rail (26), south wall (20) and east wall (22) over both legs of every step. Each wall is expanded by the 450 mm player radius on both axes.

| Seat | Replacement | Sailframe ms | Caprail ms | Rail gap, mm | South gap, mm | East gap, mm |
|---|---:|---:|---:|---:|---:|---:|
| C4 | Single 16 ms step | 27020 | 27020 | 19.162 | 10.043 | 103.543 |
| C6 | Single 16 ms step | 25169 | 24912 | 19.299 | 10.043 | 103.544 |
| A2 | Single 16 ms step | 15328 | 15328 | 18.986 | 10.043 | 103.542 |
| A8 | Single 16 ms step | 15328 | 15328 | 19.274 | 10.043 | 103.544 |
| C4 | Single 36 ms step | 27040 | 27040 | 19.162 | 9.628 | 92.636 |
| C6 | Single 36 ms step | 25189 | 24932 | 19.299 | 9.628 | 92.638 |
| A2 | Single 36 ms step | 15348 | 15348 | 18.986 | 9.628 | 92.635 |
| A8 | Single 36 ms step | 15348 | 15348 | 19.274 | 9.628 | 92.637 |
| C4 | All 71 → 90 ms | 25463 | 25798 | 150.106 | 10.108 | 30.261 |
| C6 | All 71 → 90 ms | 24064 | 24399 | 150.122 | 10.108 | 30.262 |
| A2 | All 71 → 90 ms | 15078 | 15413 | 150.110 | 10.108 | 30.261 |
| A8 | All 71 → 90 ms | 15078 | 15204 | 73.194 | 9.749 | 97.487 |

## CPU timing

[Four fresh processes](bench.json.gz) ran Sailframe, Caprail, Caprail and Sailframe on logical CPU 4 with tiered compilation off. Each discarded four warmup rounds and measured 13 batches of 16 visitors for each loft and clock. The table averages the two process medians for each release. This covers server steering with stopwatch overhead. It excludes plan creation, physics, drawing and network latency. Neither build allocated managed memory during steering.

| Clock and destination | Sailframe µs/visit | Caprail µs/visit | Sailframe ns/step | Caprail ns/step |
|---|---:|---:|---:|---:|
| 60 Hz, east | 116.45 | 125.75 | 90.65 | 97.89 |
| 60 Hz, west | 68.93 | 71.74 | 88.93 | 92.56 |
| Original intervals, east | 66.87 | 99.30 | 135.16 | 200.70 |
| Original intervals, west | 37.61 | 54.39 | 124.02 | 179.36 |
| All 71 → 90 ms, east | 64.02 | 99.63 | 141.96 | 217.93 |
| All 71 → 90 ms, west | 36.06 | 52.28 | 130.16 | 188.70 |

The largest recorded increase was on the 90 ms eastern route, which took an additional 35.61 µs of steering per visit. Some of that increase came from the extra steps. Average steering cost per step also rose, from 142 to 218 ns.

## Repeat

Run from the repository root with Python 3.10+ and .NET 10 SDK. Select the published server directories. The timing step uses psutil and accepts the number of an available CPU. Only the last command is needed to verify the committed evidence offline.

```powershell
$driver = 'game/qa/caprail_trace.py'
$a = '.local-check/sailframe-live'
$b = '.local-check/caprail-live'
python -B $driver before $a
python -B $driver after $b
python -B $driver bench $a $b 4
python -B $driver seal .local-check/caprail-trace/replay
python -B $driver verify
```
