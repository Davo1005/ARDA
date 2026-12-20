# Punchmark · movement cost and route checks

The Coalclay bot still takes the short step around the van when a direct turn would hit the corner. The two southern pings cross the yard at tick 328 and arrive at 330. The northern return crosses at 508 and arrives at 509.

## Managed allocations

The public read-only collections and the movement code now use the same ordered arrays. Wall sweeps read a span. Floor queries and ledge sweeps iterate their private array directly. The first matching floor still wins. Each of the three tested queries previously allocated a 32-byte enumerator. Each now allocates zero bytes on these calls.

| Start | First cursor | Plan, bytes | First steering call, bytes | Total, bytes |
| --- | ---: | ---: | ---: | ---: |
| Approaching the first cell | 0 | 2,600 → 840 | 0 → 0 | 2,600 → 840 |
| Reused first cell, clear | 12 | 2,120 → 840 | 3,360 → 0 | 5,480 → 840 |
| Reused first cell, blocked | 1 | 1,800 → 840 | 4,320 → 0 | 6,120 → 840 |

The [Quillbend probe](../../../../qa/quillbend_nav_cost.cs) measures the executing thread over 100 calls per operation after 20 warmups, with tiered compilation off. Following steering calls use zero bytes in both builds. The 840 bytes still allocated belong to planning. The archived enumerator and indexing fields are separate traversal controls.

## Local time per plan including the first steering call

| Tiered compilation | Run | Approach, µs | Clear, µs | Blocked, µs |
| --- | ---: | ---: | ---: | ---: |
| On | 1 | 21.69 → 9.49 | 33.52 → 17.12 | 38.92 → 17.30 |
| On | 2 | 7.00 → 4.73 | 13.42 → 7.68 | 14.82 → 6.76 |
| Off | 1 | 68.94 → 26.11 | 138.69 → 37.59 | 122.95 → 45.79 |
| Off | 2 | 54.02 → 21.68 | 132.98 → 36.87 | 153.92 → 35.98 |

The timing worker holds a bot at each starting point. A batch runs 200 plan and steer pairs at each point. The table shows medians over 24 batches per executable, alternating the order for each pair. Warmup takes four batches with tiering off and 44 with it on. Each timed set starts fresh processes. The verifier checks the loaded server, map, starting position, cursor and allocated bytes for every batch. The candidate process is labelled `pilot` in the raw timings and uses the final server beginning `9d904a1d`. The earlier indexed-list experiment is excluded. Times varied widely between runs on this PC. These timings do not measure frame rate or round duration.

## Movement and collision

* The 14 [Imprint ping cases](../../imprint/routes/) and 192 signed departures at 20 and 60 Hz match exactly. The latter include 96 clear and 96 corrected departures. Both teams still complete 42 rack goals and 42 alternate goals without contact or retry.
* Both publications also match the five ordinary room traces, 13,232 walking ticks, door returns, 220 damage probes, 21,600 van segments and 936 gate tangents. Sealing checks the original 11 ledgers byte for byte after substituting the assembly and map IDs in the three ledgers that contain them. The archive reuses Imprint, Clasp and Sunplume for those inputs.
* On all 24 maps, the test packs inputs and results, including raw doubles and drop flags, into a per-map digest. All 24 revision IDs changed and every sweep digest matched. The sample covers 176 walk surfaces and 1,117 blocks. It compares 17,248 height lookups, 39,424 floor sweeps including 3,884 drops, and 133,252 axis sweeps including 39,649 clipped moves.
* The boundary samples include each centre and both edges with adjacent representable coordinates on either side. Surface tests use both axes, either travel direction, zero movement and targets short of, on and past each lip. Block tests include the player radius, ground level, the block top and one representable value below it. These synthetic tests exercise collision boundaries even where a normal walk could not begin.

## Repeat

Use the repository root, Python 3.10+, .NET 10 and Node. Supply the two published directories. Run the timing step separately from other heavy tasks. The last command checks the committed archive without starting a server.

```powershell
$probe = 'game/qa/punchmark_nav.py'
$work = '.local-check/punchmark-nav'
$old = '.local-check/quillbend-rail'
$new = '.local-check/punchmark-print'
python -B $probe before $old $work
python -B $probe after $new $work
python -B $probe time-pair $old $new $work
python -B $probe seal $work "$work/report"
python -B $probe verify game/verification/arda-worlds/punchmark/routes
```
