# Spindle Quay · Cyan 5 and the extra cycle

[Comparison](comparison.json) · [Native samples](samples.json.gz) · [Private trials](trials.json.gz) · [Driver](../../../../qa/undertow_quay.py)

The 124 [Keelson delays](../../keelson/sweep/README.md) reproduce the original Windlass loss against Eyelet. All 124 reach the same cells, make one plan and avoid contact on both builds. Each arrives eight updates later. On the repeated 3, 99, 36, 100, 5, 43, 2, 56 ms clock the loss is 344 ms. Changing 99 to 100 raises it to 345 ms.

## Where time changes

Cyan 5 follows the eastern loft route. A case changes one duration at *reference − phase*. Steps start at zero. Each case has a movement-facing and a fixed-heading run. The archived samples retain the first differing step, 15 surrounding updates, steering transitions and full trace digests. The clock specification gives second interval, phase, fixed heading flag, reference and replacement. Frame columns are step, duration, cumulative milliseconds, route cursor, X, Y, Z, X velocity, Z velocity, yaw and cumulative contacts.

The first difference is always the 5 ms approach update at cursor 75, step 204 or 212 before subtracting the phase. Eyelet releases input and sheds 0.300 m/s. Keelson keeps steering across the single sideways step between parallel runs. Its velocity vector changes by 0.150 m/s. The feet are still 371–425 mm from the turn along Z when those choices diverge.

In the four phase-zero examples the first difference occurs at 204. The gap below is measured at the end of step 216 to cell 76 at (12, 3.6). The arrival radius is 75 mm.

| Second interval | Changed step | Eyelet gap | Keelson gap | Eyelet arrival | Keelson arrival |
|---|---|---:|---:|---:|---:|
| 99 ms | 199 to 33 ms | 68.893 mm | 88.662 mm | 20,860 ms | 21,204 ms |
| 99 ms | 201 to 70 ms | 67.623 mm | 112.125 mm | 20,854 ms | 21,198 ms |
| 100 ms | 199 to 33 ms | 71.573 mm | 90.549 mm | 20,816 ms | 21,161 ms |
| 100 ms | 201 to 70 ms | 65.905 mm | 110.371 mm | 20,809 ms | 21,154 ms |

Across all 124 paired records, Eyelet is inside the radius by the update preceding the long stride, and Keelson is outside. Eyelet spends that stride leaving the turn. Keelson spends it approaching. The difference varies farther along the path. At cursor 80 every Keelson visit trails by 104 ms, at 87 by only 5 ms. At 130 it leads by 59 ms on the 99 ms clock and trails by 50 ms on the 100 ms clock. By 131 both trail, by 294 and 245 ms respectively. The repeated stair and arrival updates leave a full cycle between final samples.

## Selecting the steering limit

The first comparison uses isolated test classes. Each pilot limits how far before the turn it can use the parallel-exit exception. When the forward distance exceeds the chosen multiple of the existing arrival radius, it accepts the ordinary brake. The entries below compare against Keelson. The 8,640 Windlass checks overlap the 25,600 checks with a single duration changed to each value from 1 to 100 ms. The latter cover references 198–201 and 207–210, all eight starting phases, two headings and second intervals 99 and 100 ms.

| Maximum distance | Prior delays recovered | New delays in 8,640 | Earlier in 25,600 | Later in 25,600 |
|---|---:|---:|---:|---:|
| 300 mm | 124 | 56 | 1,144 | 596 |
| 356.25 mm | 68 | 0 | 920 | 52 |
| 375 mm | 52 | 0 | 692 | 0 |

The first two limits transfer delay to other clocks. The 375 mm trial recovers 52 visits and leaves 72 of the earlier delays. No tested 99 or 100 ms visit gains a wall contact. The 375 mm result leaves the 100 ms step 199 to 33 ms case late and restores the 201 to 70 ms case. The 375 mm setting was selected for the Undertow candidate subject to the wider controls.

A second grid of 25,600 uses 97 and 98 ms. The 375 mm pilot gains 343 ms on 48 visits at 98 ms. Of the 25,552 ties, 300 differ only in the final distance. All **520 wall 40 contacts on the 97 ms schedule remain** with identical event records. Start the next investigation at phase 2, reference 198 to 38 ms. The change occurs on step 196. The 100 ms update at 209 reaches Z 3.64995 while targeting cell 75. Keep the two previous wall families and all unaffected schedules as controls.

## Published candidate

The [release comparison](release.json) checks the actual Undertow server separately from the steering pilots. Every recorded row in the 8,640 Windlass checks and both 25,600 single-change grids matches the selected 375 mm pilot. The [publication receipts](publication.json.gz) retain the assembly identity, table digests, control deltas and all 124 candidate trajectory digests. The offline verifier rebuilds the expected tables and checks them against the fresh native receipts.

All 25,600 repeating eastern loft visits, 2,048 original visits across both lofts, 3,456 historical variations and 20,554 fixed 60 Hz eastern movement samples reproduce Keelson exactly. The single-change grids have no new contacts or slower arrivals. In the 99/100 grid, 692 arrivals move forward by one cycle, 340 by 344 ms and 352 by 345 ms. The Windlass cases overlap that grid. The 97/98 records include the same 520 wall contacts noted above.

The candidate restores Eyelet’s arrival times in 52 of the 124 cases. In 40 of them the full movement trace also matches Eyelet. Of the 72 visits still arriving later than Eyelet, 32 match Keelson’s full movement trace. A tied clock can hide a different approach.

## Repeat

Verify the archives offline from the repository root with Python 3.10 or newer.

```text
python -B -X utf8 game/qa/undertow_quay.py verify
python -B -X utf8 game/qa/undertow_quay.py verify-release
```

For fresh recordings use the .NET 10 SDK, Eyelet, Keelson and Undertow Release publications and the unmodified Keelson steering source. The commands below use PowerShell 7 and scratch files only. The driver reads the unchanged [Windlass](../../windlass/sweep/README.md) and [Keelson](../../keelson/sweep/README.md) controls from their archives and stores replacement rows for every pilot difference. The extra 97 and 98 ms controls are recorded directly.

```powershell
$q = 'game/qa/undertow_quay.py'
$d = '.local-check/undertow-quay'
python -B -X utf8 $q eyelet .local-check/eyelet-live
python -B -X utf8 $q keelson .local-check/keelson-live
git show b3a7eed6:game/work/full-game/PrismYard.Server/BotRoute.cs | Set-Content -Encoding utf8NoBOM "$d/Original.cs"
python -B -X utf8 $q test .local-check/keelson-live "$d/Original.cs"
python -B -X utf8 $q seal "$d/replay"
python -B -X utf8 $q release .local-check/undertow-live
python -B -X utf8 $q seal-release "$d/replay"
python -B -X utf8 $q verify "$d/replay"
```
