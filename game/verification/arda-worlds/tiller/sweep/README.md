# Spindle Quay · Timing the loft exit

[Comparison](comparison.json) · [Every arrival change](changes.json.gz) · [Replay driver](../../../../qa/tiller_sweep.py)

Send a single bot from either team to either loft. Each visit uses one of 16 seats, one of eight starting phases and either a fixed heading or a heading that follows travel. Wall contacts and arrival times come from native movement. Elapsed milliseconds measure simulated travel. The steering timer measures local CPU time separately.

## Test clocks

* The [main replay](after-stress.json.gz) uses four repeating clocks across 2,048 visits. The fourth clock is 3, 71, 36, 100, 5, 43, 2 and 56 ms.
* The [full sweep](after.json.gz) changes the second interval to 16, 17, 33, 36, 50, 70, 71, 75, 80, 82, 86, 90, 94, 97, 99 or 100 ms. Each setting has 512 visits. Its 71 ms trials repeat the main clock exactly.
* The [3,456 variations](after-vary.json.gz) use 64 eastern approaches selected by [Bluewake's original contact ticks](../../breakwater/traces/before-stress.json.gz). Each tests six replacement windows and nine durations. Both releases use the same ticks even when a newer runner clears the wall sooner. The 576 whole-clock replacements of the 71 ms interval repeat sweep cases. Other windows include unchanged controls.
* The [60 Hz receipts](regular.json) cover 20,554 eastern movement samples, including the inputs in the [Keelturn tape](../../keelturn/traces/after.json.gz). The west run has a separate 12,401-step timing control.

These sets overlap. The verifier recomputes each arrival clock, checks the assigned route and rejects a new wall contact, a failed arrival or a repeated plan. The movement driver also checks that each step leaves the visitor grounded on a legal position.

## Arrival changes

Compared with [Starboard](before.json.gz), **64 of 8,192 visits finish earlier** on Tiller. The other 8,128 tie. The five affected runners all approach the east loft with 100 ms in place of 71 ms. Each result below covers both headings.

| Runner | Starting phases | Earlier by | Visits |
|---|---|---:|---:|
| Cyan 5 | 0–7 | 105 ms | 16 |
| Amber 4 | 4–7 | 105 ms | 8 |
| Amber 1 and Amber 7 | 0–7 | 240 ms | 32 |
| Amber 6 | 0–3 | 240 ms | 8 |

All plans match, and no bot touches a wall on either release. Of the tied visits, 7,930 records match in full and 198 differ only in final distance from the goal. The largest final distance across the sweep is 317 mm. The 512 visits at 90 ms retain their arrival clocks. All 2,048 main records match. All 3,456 variations keep their clocks, with 34 differences in final distance only.

## Prior wall contacts

[Before Caprail](../../caprail/sweep/before.json.gz), Sailframe recorded 5,536 contacts in 3,140 of these visits. Starboard reproduces Caprail's [results](../../caprail/sweep/after.json.gz) after replacing the publication IDs. All 5,052 originally clear visits retain their Sailframe arrival clocks. Their complete Starboard records match Tiller.

Among the clear visits, 4,096 run west and 956 run east. The additional [Starboard](before-probe.json.gz) and [Tiller](after-probe.json.gz) traces of these eastern visits agree on every zero-input steering update before arrival. Only 20 release movement near the loft exit. These are Amber 2 on the 16 ms clock and phases 4 and 5 on the 17 ms clock. Another 48 Cyan 5 visits release movement farther back near (11.6, 3.6).

Cyan 5 at phase zero took 20,644 ms on Sailframe, 21,289 ms on Starboard and 21,184 ms on Tiller. A **540 ms delay remains** against Sailframe's wall-touching run. Across the complete matrix Tiller arrives earlier than Sailframe in 374 cases, ties in 6,116 and arrives later in 1,702.

## Local steering cost

The [four processes](bench.json.gz) ran on logical CPU 4 in Starboard, Tiller, Tiller, Starboard order. Each used four warmup rounds and 13 timed rounds with tiered compilation disabled. Each batch visits the loft from all 16 seats. Values average the two run medians per release.

| Clock | Loft | Starboard µs per visit | Tiller µs per visit | Starboard ns per update | Tiller ns per update |
|---|---|---:|---:|---:|---:|
| 60 Hz | East | 125.15 | 129.92 | 97.42 | 101.13 |
| 60 Hz | West | 72.39 | 75.33 | 93.40 | 97.19 |
| Original 71 ms | East | 101.33 | 101.65 | 204.81 | 205.46 |
| Original 71 ms | West | 55.27 | 55.80 | 182.25 | 184.00 |
| 90 ms | East | 98.50 | 100.58 | 215.45 | 219.99 |
| 90 ms | West | 52.99 | 54.48 | 191.25 | 196.64 |

Steering cost rose by up to 4.77 µs per visit here. The measured steering loop allocated zero managed bytes. These local CPU timings exclude planning, movement, networking and rendering. Small differences may vary between runs.

## Reproduce

From the repository root, Python 3.10 or later checks the archive offline against the Sailframe and Caprail records.

```powershell
python -B game/qa/tiller_sweep.py verify
```

For new measurements, use the .NET 10 SDK, Python with psutil and the separate published builds. Choose an available logical CPU for timing. The last command saves a separate archive under the scratch directory and verifies it.

```powershell
$d = 'game/qa/tiller_sweep.py'
$a = '.local-check/starboard-live'
$b = '.local-check/tiller-live'
python -B $d before $a
python -B $d after $b
python -B $d bench $a $b 4
python -B $d seal .local-check/tiller-sweep/replay
```
