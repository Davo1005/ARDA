# Breakwater · east loft turn replay

The original irregular schedule produced 128 contacts in 64 east loft visits. Breakwater removes all of them. The four affected visitors reach the same destination on the same final step, with the same recorded duration in both headings and all eight phases. All 2,048 standard trials retain the same planned cells and arrival times. At 60 Hz all 20,554 eastern frames match the earlier recording.

## How to read the movement

[Before](before.json.gz) and [after](after.json.gz) record one run from each of the 16 starts with the actor facing the direction of travel. The route uses the published planner and player physics with no occupied cells. Each actor is Fitter with slot 19. The eight movement steps repeat at 3, 71, 36, 100, 5, 43, 2 and 56 ms, starting at the first duration. The clocks are controlled inputs. They do not estimate how often a live room would have this timing.

In `traces.c4.frames[602]`, `ms` is the time before movement and `dt` is the duration. Add them for the time of the recorded position and heading. `prev` and `cursor` span the steering decision. `target` gives its grid point. `forward` and `strafe` are inputs. `vx0` and `vz0` are incoming velocity. `vx`, `vz`, `speed` and the cumulative `contacts` are measured after stepping.

On Bluewake, C4 turned south at tick 600 carrying 1.434 m/s to the east. The 71 ms step at 601 left just 13.713 mm of room. At 602 the 36 ms step requested another 23.742 mm east and the stair rail stopped the final 10.028 mm. At the next turn, C4 carried 0.900 m/s east into tick 626. The 100 ms step at 627 requested 48.308 mm east with 44.735 mm free. Wall 22 clipped the last 3.573 mm. The verifier integrates the lateral request from the actual input, heading and acceleration budget and checks it against the recorded movement.

Breakwater caps forward input at 0.5 when the bot has passed a grid corner and another 15 cm along its incoming direction would take it into a wall. The following gaps are the minimum sampled distances from the centre to the original contact plane along each exit, accounting for the player radius. Ticks are zero-based. All four phase-zero arrivals retain the original duration.

| Seat | Old contacts at 26 / 22 | Breakwater gaps in mm at 26 / 22 | Arrival, ms |
| --- | ---: | ---: | ---: |
| C4 | 602 / 627 | 19.16 / 30.58 | 27,075 |
| C6 | 570 / 595 | 19.30 / 30.58 | 25,224 |
| A2 | 306 / 331 | 18.99 / 30.58 | 15,383 |
| A8 | 306 / 331 | 19.27 / 30.58 | 15,383 |

## Independent timing controls

The [Bluewake](before-stress.json.gz) and [Breakwater](after-stress.json.gz) stress runs cover both lofts, all 16 seats, movement-facing and fixed yaw 1.27 radians, four timing schedules and all eight starting phases. The [60 Hz controls](regular.json) record the hashes of complete native captures, checked against the [Keelturn tape](../../keelturn/traces/after.json.gz) with current publication identities.

[Additional baseline](before-vary.json.gz) and [candidate](after-vary.json.gz) runs take the 64 affected approaches and vary either 71 or 100 ms independently. Each interval is replaced with 16, 36, 50, 70, 71, 80, 90, 99 or 100 ms. `whole` changes every occurrence of one duration. `first` and `second` change one step each, using the original contact ticks for both builds. For C4 in phase zero, these are 601 and 603 around the first contact, 625 and 627 around the second. The other steps follow the original schedule.

Changing only step 601 to 16 ms postponed the first touch to 603 on Bluewake. Changing only 627 to 16 ms postponed the second touch to 631. By contrast, replacing every 71 ms step by 50 ms or every 100 ms step by 90 ms avoided both walls. The speed carried into the turn matters even when the impact step is short.

These 3,456 paired trials include unchanged controls. Contacts fell from 5,834 to 906. No trial added a new wall to its prior set. All arrived on their original plan. Arrival times were unchanged in 3,344 trials, earlier in 80 by up to 364 ms and later in 32 by 45 or 314 ms.

| Wall | Bluewake | Breakwater |
| --- | ---: | ---: |
| 20 | 240 | 240 |
| 22 | 2,820 | 468 |
| 26 | 2,774 | 198 |

532 trials still touch at least one wall. For follow-up, replacing every 71 ms interval with 90 ms reproduces 64 contacts at 20, 64 at 22 and 62 at 26. Varying only the 71 ms step preceding the second turn to 16 or 36 ms leaves 22 as the only remaining contact in each of those 128 visits. Neither wall 21 nor 29 was touched in the timing variations.

## Timing

[Four separate processes](bench.json.gz) run baseline, candidate, candidate and baseline, pinned to logical CPU 4 with tiered compilation off. Each discards four warm-up rounds and records 13 batches of 16 starts per loft and cadence. The [comparison](comparison.json) reports batch medians. These readings include the stopwatch overhead and exclude the renderer, other actors and network traffic.

| Median per operation | Bluewake runs | Breakwater runs |
| --- | ---: | ---: |
| 60 Hz east plan, µs | 531.3 / 530.5 | 536.5 / 536.6 |
| Burst east plan, µs | 538.4 / 527.5 | 537.2 / 530.7 |
| 60 Hz east steering, ns | 71.64 / 71.54 | 81.26 / 81.29 |
| Burst east steering, ns | 91.85 / 91.49 | 115.73 / 116.36 |
| 60 Hz west steering, ns | 69.63 / 70.23 | 78.94 / 79.32 |
| Burst west steering, ns | 86.54 / 87.45 | 111.56 / 108.84 |
| 60 Hz east movement, ns | 1,352 / 1,353 | 1,356 / 1,357 |
| Burst east movement, ns | 1,384 / 1,389 | 1,389 / 1,396 |

Steering added about 12 µs over a full eastern visit and 7 µs in the west at either cadence. No managed allocations occurred during steering. Planning allocation stayed the same.

## Repeat

From the repository root use Python 3 with psutil, .NET 10 and both publications. Replace 4 with a suitable logical CPU if necessary. Run the baseline first since it defines the event ticks for the one-step tests. The last command runs offline.

```powershell
$q = 'game/qa/breakwater_trace.py'
$a = '.local-check/bluewake-live'
$b = '.local-check/breakwater-live'
python -B $q before $a
python -B $q after $b
python -B $q bench $a $b 4
python -B $q seal .local-check/breakwater-trace/replay
python -B $q verify game/verification/arda-worlds/breakwater/traces
```
