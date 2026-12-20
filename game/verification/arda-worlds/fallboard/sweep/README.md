# Frostwheel · The turn off the ledge

[Results](comparison.json) · [Replay driver](../../../../qa/fallboard_sweep.py) · [Windlass probes](before-probe.json.gz) · [Changed visits](changes.json.gz)

**Amber 2 reaches Cyan spawn 105 ms earlier** on the 100/63 clock at phase 5. Both runs enter the ledge at 3,661 ms on step 91. Fallboard turns toward the last leg 139 ms sooner. It spends 34 ms more on that leg, finishing at 10,877 ms. That puts this visit 100 ms ahead of [Typebar](../../freewheel/traces/before-stress.json.gz), where it finished at 10,977 ms.

| Checkpoint | Windlass | Fallboard |
|---|---:|---:|
| Exit step | 157 | 153 |
| Exit time | 6,319 ms | 6,180 ms |
| Distance to corner | 57.358 mm | 61.014 mm |
| Last leg | 4,663 ms | 4,697 ms |
| Last steering step | 271 | 269 |
| Arrival time | 10,982 ms | 10,877 ms |
| Distance to final cell at decision | 9.196 mm | 37.250 mm |

Step numbers start at zero. The clock repeats 3, 71, 36, 100, 5, 43, 2 and 63 ms. Phase 5 starts with 43 ms. Arrival includes the final update. The 105 ms difference spans two updates of 100 and 5 ms. These discrete arrival times depend on the update schedule.

## Both teams

Each visit runs a single bot. Its heading follows movement or stays fixed. The repeating interval set pairs every fourth duration from 79 through 100 ms with every eighth duration from 40 through 75 ms. Both Cyan 2 and Amber 2 make the return to the opposing spawn from all eight starting phases.

| Set | Visits | Earlier | Tied | Later | Largest gain |
|---|---:|---:|---:|---:|---:|
| Standard routes | 4,736 | 12 | 4,724 | 0 | 45 ms |
| Repeating intervals | 25,344 | 718 | 24,626 | 0 | 281 ms |
| One change near the exit | 6,336 | 714 | 5,622 | 0 | 278 ms |
| One change near the finish | 2,304 | 288 | 2,016 | 0 | 278 ms |

The standard set covers 64 routes, five fixed update rates and eight phases of four irregular clocks. All 640 fixed-rate results are identical. The 12 gains are Amber 2 on 100/56 at phases 0–3, 6 and 7 in both headings. All 32 Amber 2 and Cyan 2 visits under 100/56 repeat in the interval set.

Only Amber 2 changes in the interval set. Its entry records match in every visit. It turns off the ledge sooner in 796 visits and arrives earlier in 359 per heading. The largest gains occur at 96/70 and 97/69 in phases 4 and 5. Among ties, 158 visits have changed trajectories. All 12,672 Cyan 2 visits and every 94/60 and 99/54 control remain identical. Within the [historical 2,992 visits](../../freewheel/traces/before-stress.json.gz), Fallboard finishes earlier than Typebar in 744 cases and ties in 2,248. Windlass had 608 earlier, 2,383 ties and the one 5 ms delay at phase 5.

## Single interval changes

At 100/63, take Amber 2’s [Runout](../../runout/sweep/README.md) exit step and last step separately for each starting phase. Both releases use these fixed references. The driver replaces one duration at offsets −12 through +9 from the exit, or −9 through −2 from the last step. The 18 duration choices are 1, 2, 3, 5, 16, 33, 36, 43, 54, 56, 60, 63, 70, 71, 80, 90, 99 and 100 ms. Each case runs both headings.

All 8,640 visits reach the assigned step. On Fallboard, the 36 phase 5 cases at offset −2 from the last step change the duration of the arrival update itself. The 480 original-duration checks repeat the base clock. Excluding them, 670 of 5,984 changes near the exit and 272 of 2,176 near the finish arrive earlier. The table includes those controls and the 100/56 overlap, so the sets share some visits.

## Geometry

All visits finish on one matching plan with no wall contacts, movement corrections or missing footing. The driver checks the final steering decision against the centre of the last planned cell. The largest gaps are 74.973 mm for standard visits, 74.985 mm on the repeating intervals and 74.988 mm on the single changes, all inside the 75 mm radius.

At a corner the feet can also pass through the arrival disk between samples. The verifier independently checks the X movement followed by Z. In the repeating set 270 Amber exits use this crossing rule on each build. Every single-change exit qualifies at the sample, with a maximum gap of 74.9994 mm.

## Local steering cost

[Four separate processes](bench.json.gz) ran on logical CPU 4 in Windlass, Fallboard, Fallboard, Windlass order with tiered compilation disabled. Each process warmed up four times and recorded 13 rounds. The two general clocks cover 26 historical routes per round. Each runner-specific batch repeats the same visit 16 times. The table averages each build’s two process medians.

| Group | Windlass µs per visit | Fallboard µs per visit | Windlass ns per step | Fallboard ns per step |
|---|---:|---:|---:|---:|
| 26 routes at 60 Hz | 80.718 | 82.004 | 91.162 | 92.615 |
| 26 routes at 100/56 | 64.435 | 64.668 | 185.567 | 186.279 |
| Amber 2 at 94/60 | 41.281 | 41.944 | 146.909 | 149.266 |
| Cyan 2 at 94/60 | 53.181 | 54.156 | 152.382 | 155.175 |
| Amber 2 at 99/54 | 41.359 | 41.885 | 145.120 | 146.963 |
| Cyan 2 at 99/54 | 51.547 | 52.075 | 147.698 | 149.212 |
| Amber 2 at 100/63 phase 5 | 40.259 | 40.359 | 148.012 | 149.480 |
| Cyan 2 at 100/63 phase 5 | 50.785 | 50.478 | 151.144 | 150.233 |

No timed visit contacted a wall. Steering allocated zero managed bytes. The median steering cost increased slightly in most groups, including 0.100 µs per visit on Amber 2 at 100/63. These local costs cover steering alone. Planning and movement have separate timers, and results vary between runs.

## Reproduce

Python 3.10 or newer can verify the committed measurements offline from the repository root.

```text
python -B -X utf8 game/qa/fallboard_sweep.py verify
```

The Windlass standard and repeating records match [Runout’s stored visits](../../runout/sweep/README.md) after updating the publication identity. The verifier restores these records, loads the Windlass single changes and replaces each different row with its full Fallboard record. It checks the resulting digests, clocks, turns and timing batches against [the comparison](comparison.json).

A new measurement needs the .NET 10 SDK, Python with psutil, and both Release publications including their web assets. Choose an available logical CPU and keep the system idle for the timing step.

```text
python -B -X utf8 game/qa/fallboard_sweep.py before .local-check/windlass-live
python -B -X utf8 game/qa/fallboard_sweep.py after .local-check/fallboard-live
python -B -X utf8 game/qa/fallboard_sweep.py bench .local-check/windlass-live .local-check/fallboard-live 4
python -B -X utf8 game/qa/fallboard_sweep.py seal .local-check/fallboard-sweep/replay
python -B -X utf8 game/qa/fallboard_sweep.py verify .local-check/fallboard-sweep/replay
```
