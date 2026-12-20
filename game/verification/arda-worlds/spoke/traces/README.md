# Frostwheel · Amber 2 at the ledge exit

[Offline viewer](../index.html) · [All comparisons](comparison.json) · [Replay driver](../../../../qa/spoke_trace.py) · [Earlier ledge study](../../freewheel/traces/README.md)

Send one runner towards the opposite spawn. Repeat 3, 71, 36, 99, 5, 43, 2 and 54 ms from the first interval. The table uses zero-based updates. Entry and exit times are the start of steering towards points 69 and 136, respectively. Arrival time includes the last movement.

| Build | Enter, step / ms | Along ledge, ms | Exit, step / ms | Final stretch, ms | Arrive, step / ms |
|---|---:|---:|---:|---:|---:|
| [Typebar](typebar-99.json.gz) | 102 / 4,013 | 2,456 | 164 / 6,469 | 4,700 | 284 / 11,169 |
| [Freewheel](freewheel-99.json.gz) | 96 / 3,756 | 2,891 | 170 / 6,647 | 4,624 | 288 / 11,271 |
| [Caprail](before-99.json.gz) | 96 / 3,756 | 2,891 | 170 / 6,647 | 4,624 | 288 / 11,271 |
| [Spoke](after-99.json.gz) | 96 / 3,756 | 2,713 | 164 / 6,469 | 4,700 | 284 / 11,169 |

Freewheel reached the ledge 257 ms earlier than Typebar, spent 435 ms longer alongside it and saved 76 ms on the final stretch. That left a **102 ms delay**. Caprail reproduced the same movement. Spoke retains the earlier entry, saves 178 ms at the exit and reaches the goal at Typebar’s time.

## What changed in the turn

* Through step 159 the Caprail and Spoke frames match. On step 157, X finishes within 65.85 mm of the exit at (−8, 8). The runner is still 263.39 mm from that point. Both builds aim at the exit on 158 and 159, then momentum carries X to −8.08184.
* On steps 160–163 Caprail aims parallel to the ledge again. Spoke keeps aiming at the clear exit. The first changed steering update is at 6,260 ms. By the end of 163 the runner is 59.97 mm from the exit, inside the 75 mm arrival disk. Caprail reaches that disk on 169. Each runner switches to full forward input on the next update.
* Momentum still takes the runner 142.91 mm beyond the exit along X on step 161, compared with 143.18 mm on Caprail. Both keep a minimum 455.03 mm gap in Z from the feet centre to the raised edge while alongside it. This checks the X then Z movement against the lip at Z = 8.2. The arrival disk is separate from the 450 mm player radius.
* Cyan 2 matches frame for frame across the four builds on this clock, arriving at 13,673 ms. On the ordinary 100/56 ms clock Cyan 2 retains Freewheel’s 632 ms saving at 13,803 ms. Amber 2 still arrives at 11,004 ms.

## Two-team checks

All **4,736** main trial records match Caprail, including plans, motion and arrival clocks. They cover 64 routes, two facing modes, five fixed rates and all eight phases of four irregular schedules. There are 640 fixed-rate controls and 2,696,848 movement steps in total.

The additional **2,992** trials use Amber 2 and Cyan 2, fourth intervals of 90–100 ms, eighth intervals of 48–64 ms and all eight phases. Spoke changes 54 Amber trajectories. Of those, 49 finish earlier by up to 208 ms and five tie. No visit finishes later than Caprail. Every Cyan trial matches. Both suites finish with no wall contacts, axis corrections or airborne steps on either current build.

Eleven of the original 32 delays against Typebar are gone. Five were 102 ms on 99/54 and six were 101 ms on 100/53. The remaining 21 Amber cases still trail Typebar by 45 ms (16), 43 ms (4) or 5 ms (1). One case to replay is 94/60 at phase zero. Individual results are in `times.originalDelays`.

The independent passage checks cover 50 accepted turns in the main set and 471 in the variation set. Each keeps the next cell and turn reachable at the current grade. On 8 main and 209 additional approaches the diagonal all the way from entry to exit is blocked. These are reverse runs along points 36–69. Carrying the offset beside the raised edge preserves the route.

## CPU cost

[Four runs](bench.json.gz) used logical CPU 4 in Caprail, Spoke, Spoke, Caprail order, with tiered compilation disabled. Each run warmed up four times and recorded 13 batches per clock. The table averages the two run medians for each build. Each 99/54 batch sends the same seat through 16 independent visits. Each other batch covers 26 routes.

| Steering per visit | Caprail, µs | Spoke, µs | Change, µs |
|---|---:|---:|---:|
| 60 Hz | 79.9075 | 78.9980 | −0.9095 |
| 100/56 | 62.9580 | 62.9155 | −0.0425 |
| Amber 2, 99/54 | 40.1685 | 40.7095 | +0.5410 |
| Cyan 2, 99/54 | 51.7065 | 50.8090 | −0.8975 |

The Amber 2 focus visit used four fewer updates and cost 0.541 µs more steering time. Steering allocated no managed bytes. These local measurements exclude planning, movement, networking and rendering. Small differences can vary across machines and runs.

## Reproduce

Offline verification reads the checked-in archives, including Freewheel's original reference files. From the repository root use Python 3.10 or later.

```powershell
python -B game/qa/spoke_trace.py verify
```

For fresh measurements use the .NET 10 SDK, Python with psutil and separate Release publications of Typebar (`904be935`), Freewheel (`bf389303`), Caprail (`dc7860b4`) and Spoke. Replace 4 with an available CPU if needed. The final command verifies the regenerated comparison and writes it under the scratch directory.

```powershell
$d = 'game/qa/spoke_trace.py'
python -B $d typebar .local-check/typebar-live
python -B $d freewheel .local-check/freewheel-live
python -B $d before .local-check/caprail-live
python -B $d after .local-check/spoke-live
python -B $d bench .local-check/caprail-live .local-check/spoke-live 4
python -B $d seal .local-check/spoke-trace/replay
```
