# Icebound · Frostwheel floor edges

Icebound removes the 26 [previously recorded](../../keelturn/checks/regression.json) contacts at 60 Hz. Across both teams, all 4,736 test runs reach their destinations on their original grid plans. Every Icebound step keeps the requested displacement, valid footing and the correct surface height. The affected visits take one to three extra steps at 60 Hz.

## Why the contact counter understated the issue

At the edge of the ramp and deck the bot wants to follow z = 8. The rising surface starts at z = 8.2, within the 0.45 m player radius. The engine moves along X first, then checks the Z step at that new X. A small correction towards increasing Z now meets an upward ledge. The first correction increments the contact counter. Subsequent corrections against the same ledge can lose movement without another event.

| 60 Hz approach | Visits | Blocked Z steps before | After |
| --- | ---: | ---: | ---: |
| Cyan to studio | 8 | 8 | 0 |
| C2 to opposite spawn | 1 | 1 | 0 |
| Amber to parlour and kitchen | 16 | 1,840 | 0 |
| A2 to opposite spawn | 1 | 110 | 0 |

C1 turns from cell 10586 at (−7.2, 8) to 10617 at (5.2, 8). On step 347, X reaches −6.997066. The lip of ramp 5 is just 0.587 mm high there. It cuts 7.011 mm of requested travel towards increasing Z. A1 moves west from cell 10616 towards 10586. On step 411 the 1.6 m deck at X = 3.900816 cuts 0.259 mm. Deck and ramp continue to constrain the same movement through step 525. Icebound carries the offset along the edge. C1 crosses at z = 7.96447 and A1 at z = 8.03534.

[Breakwater](before.json.gz) and [Icebound](after.json.gz) store the original 26 visits. Read `traces["c1/transom-studio"].frames[347]` for the position after 348 steps. The frame includes input, heading, velocity before and after, cursor and its planned grid target. On restricted steps `detail` gives the position before movement, intended travel and wall limits. The driver independently integrates player input, performs wall then ground sweeps on both axes, and compares the result to the actual player step. [Comparison](comparison.json) attributes 1,449 lost steps to the ramp and 510 to the deck.

## Alternate timing and facing

[Before](before-rates.json.gz) and [after](after-rates.json.gz) cover all 16 starts, three rooms and the opposite spawn. Each uses movement-facing and fixed yaw 1.27 rad, rates of 20, 30, 40, 50 and 60 Hz, then four irregular step schedules starting at all eight phases. These runs follow the planner with an empty occupancy set.

* The earlier build had 108,390 clipped floor corrections and four wall clips in 2,694,346 steps. The 1,916 contact events include four against wall 30 on A2's opposite-spawn run in schedule 3, phases 6 and 7. C6 also stepped off the ramp for nine frames on each of four studio runs at phases 0 and 1.
* All 2,697,232 Icebound steps passed without contact, lost movement or an airborne frame. All 2,812 control visits outside the original 26 paths have matching records.
* At 60 Hz seven affected visits take one extra step, thirteen take two, and six take three. Across all fixed rates the largest delay is 100 ms. Irregular arrivals range from 210 ms sooner to 632 ms later.

### C2 follow-up

The largest delay occurs on the opposite-spawn route in schedule 3, repeating 3, 71, 36, 100, 5, 43, 2 and 56 ms. The [original](before-burst.json.gz) and [changed](after-burst.json.gz) phase-zero recordings show the same cells. At Icebound step 215 the segment passes within 30.05 mm of (5.2, 8) but both endpoints lie outside the 75 mm arrival radius. At 247 it crosses (5.2, 13.2) between samples. Both times the bot returns to the waypoint. Cursor 118 begins 16 steps later and the final step moves from 348 to 364. An isolated follow-up can test whether accepting a between-sample crossing is safe when the next turn is also clear.

## CPU

[Four runs](bench.json.gz) used one logical CPU with tiered compilation off in baseline, candidate, candidate, baseline order. Each discarded four warm-ups and measured 13 batches across the 26 paths at 60 Hz and in the phase-zero burst. The medians include stopwatch overhead. They exclude rendering and network traffic.

| Per operation | Breakwater runs | Icebound runs |
| --- | ---: | ---: |
| 60 Hz planning, µs | 175.2 / 171.8 | 173.1 / 171.7 |
| 60 Hz steering, ns | 75.2 / 74.8 | 78.1 / 79.1 |
| 60 Hz movement, ns | 905.6 / 911.6 | 930.2 / 935.2 |
| Burst steering, ns | 103.1 / 102.4 | 112.4 / 112.5 |

Steering cost about 3–4 µs more per visit. It allocated zero managed bytes. Planning allocations were unchanged.

## Repeat

Use Python 3 with psutil and .NET 10 from the repository root. Choose an available logical processor in place of 4 if needed. Only the last command is required for offline verification.

```powershell
$q = 'game/qa/icebound_trace.py'
$a = '.local-check/breakwater-live'
$b = '.local-check/icebound-live'
python -B $q before $a
python -B $q after $b
python -B $q bench $a $b 4
python -B $q seal .local-check/icebound-trace/replay
python -B $q verify game/verification/arda-worlds/icebound/traces
```
