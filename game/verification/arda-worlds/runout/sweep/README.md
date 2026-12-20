# Frostwheel · The final run from the ledge

[Measurements](comparison.json) · [Replay driver](../../../../qa/runout_sweep.py) · [Tiller standard visits](before-rates.json.gz) · [Tiller interval visits](before-stress.json.gz) · [Runout changes](changes.json.gz)

Running toward Cyan spawn, Amber 2 now reaches the destination **251 ms earlier** on the 94/60 clock. The change occurs after the runner leaves the ledge. Both builds choose point 136 on step 162 at 6,354 ms. The final leg takes 4,639 ms on Runout, down from 4,890 ms on Tiller.

## Checkpoints

Use 3, 71, 36, 94, 5, 43, 2 and 60 ms in order, starting at the first interval. For the 99/54 control replace only the fourth and eighth intervals. Each runner faces its direction of travel. Step numbers start at zero. Arrival times include the last update.

| Runner | Clock | Tiller ms | Runout ms | Tiller final step | Runout final step |
|---|---|---:|---:|---:|---:|
| Amber 2 | 94/60 | 11,244 | 10,993 | 286 | 280 |
| Amber 2 | 99/54 | 11,169 | 11,169 | 284 | 284 |
| Cyan 2 | 94/60 | 13,711 | 13,711 | 348 | 348 |
| Cyan 2 | 99/54 | 13,673 | 13,673 | 348 | 348 |

On the 94/60 return the feet finish the approach to the first corner 76.530 mm from its centre. The prior X then Z movement passes within 2.397 mm. That qualifies as a crossing of the 75 mm arrival disk. At the exit, the feet are 51.760 mm from the turn when the next target is selected. Both builds agree at each checkpoint.

The final arrival uses the feet position at the start of the steering update and the last planned cell. On this clock the last decision is 38.162 mm from the cell on Tiller and 30.603 mm on Runout. A separate distance measured after movement refers to the requested destination, which may lie off the grid centre.

## Two-team replay

The **25,344 interval visits** combine fourth intervals of 79–100 ms, eighth intervals of 40–75 ms, eight starting phases, two headings and both runners. Of the 12,672 Amber visits, 440 finish earlier by 201–257 ms, split evenly across fixed heading and movement-facing runs. Another 732 have a changed trajectory with a tied clock. All 12,672 Cyan visits and all 32 visits under 99/54 are identical. Nobody finishes later. Amber's ledge entry and exit records match on every interval visit.

The **4,736 standard visits** cover 64 routes from both teams, two headings, five fixed update rates and eight phases of four irregular clocks. The 100/56 controls overlap the interval set on 32 visits. All 640 fixed-rate records are identical. Of 72 changed trajectories on the fourth clock, Amber 7 reaches the studio 255 ms earlier in 16 cases and Amber 2 reaches it 212 ms earlier in four. The other 52 tie, including four Cyan 2 visits to the green parlour.

Every plan matches. All routes stay grounded with no wall contacts or corrected movement axes. No final decision exceeds the 75 mm radius. The greatest distance on Runout is 74.973 mm in the standard set and 74.985 mm on the interval matrix. All 1,696 accepted between-step turns pass an independent X then Z check. Of the Amber exits, 270 use that crossing test. The largest sampled exit gap that qualifies directly is 74.991 mm. On 730 Amber entries the whole diagonal to the exit is blocked. The next step and the corner remain reachable on the same floor, and the runner keeps the established route beside the ledge.

## One remaining delay against Typebar

The [earlier 2,992-visit subset](../../freewheel/traces/before-stress.json.gz) uses one heading. Of the 21 Tiller visits that trailed Typebar, 20 now finish earlier than Typebar. **Amber 2 at 100/63, phase 5** still takes 10,982 ms against Typebar's 10,977. Typebar finishes on step 270. Both Tiller and Runout take one more 5 ms update. Their trajectories match and the final steering decision is 9.196 mm from the target cell. This comparison covers 608 earlier visits, 2,383 ties and one later visit relative to Typebar.

## Steering cost

[Four timed processes](bench.json.gz) ran on logical CPU 4 in Tiller, Runout, Runout, Tiller order, with tiered compilation off. Each warmed up four times and recorded 13 batches per clock. The 60 Hz and 100/56 batches cover the original 26 routes. Each seat-specific batch repeats 16 independent visits. The table averages the two run medians from each build.

| Clock | Tiller µs per visit | Runout µs per visit | Change µs | Tiller ns per step | Runout ns per step |
|---|---:|---:|---:|---:|---:|
| 60 Hz | 82.106 | 83.689 | 1.583 | 92.731 | 94.518 |
| 100/56 | 65.066 | 64.683 | -0.383 | 187.384 | 186.282 |
| Amber 2, 94/60 | 41.188 | 42.385 | 1.197 | 143.511 | 150.834 |
| Cyan 2, 94/60 | 54.116 | 53.035 | -1.081 | 155.060 | 151.961 |
| Amber 2, 99/54 | 42.047 | 42.313 | 0.266 | 147.533 | 148.465 |
| Cyan 2, 99/54 | 51.910 | 54.403 | 2.494 | 148.738 | 155.883 |

Steering allocated no managed bytes in these runs. The timer excludes planning, movement, networking and rendering. Small CPU differences vary across runs.

## Repeat

The archive stores complete Tiller records and full replacement rows for every Runout difference. The verifier restores both Runout tables, checks their recorded hashes and validates the Tiller baseline against [Spoke](../../spoke/traces/README.md). Python 3.10 or later can run this offline from the repository root.

```powershell
python -B game/qa/runout_sweep.py verify
```

For new measurements use the .NET 10 SDK, Python with psutil and separate Release publications. Pick an available logical CPU. The final command verifies the regenerated comparison in the scratch directory.

```powershell
$d = 'game/qa/runout_sweep.py'
$a = '.local-check/tiller-live'
$b = '.local-check/runout-live'
python -B $d before $a
python -B $d after $b
python -B $d bench $a $b 4
python -B $d seal .local-check/runout-sweep/replay
```
