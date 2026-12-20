# Spindle Quay · Cyan 5 at the loft approach

[Results](comparison.json) · [Native replay driver](../../../../qa/windlass_sweep.py) · [Timing batches](bench.json.gz)

The eastern loft takes **345 ms less travel time** for Cyan 5 at phase zero on the repeating 3, 100, 36, 100, 5, 43, 2, 56 ms schedule. Eyelet took 21,184 ms and Windlass takes 20,839 ms. Both plans visit the same cells. These are simulated travel times for a lone bot on a quiet map. CPU times appear separately below.

## Repeating clocks

The [Eyelet](before.json.gz) and [Windlass](after.json.gz) runs change the second interval to every integer from 1 to 100 ms. Every interval has 256 visits to the sailmaker’s loft, from 16 seats across both teams, eight starting phases and two headings. One heading follows movement and the other holds a fixed aim.

All 25,600 visits arrive with one matching cell plan and zero wall contacts on both builds. Cyan 5 is the only seat whose elapsed time changes. These are the 40 earlier arrivals, including both headings. No visit takes longer.

| Second interval | Starting phases | Visits | Time saved | Phase zero before | Phase zero after |
|---:|---|---:|---:|---:|---:|
| 93 ms | 0, 1, 4–7 | 12 | 293 ms | 20,855 ms | 20,562 ms |
| 99 ms | 0, 1, 4–7 | 12 | 344 ms | 21,227 ms | 20,883 ms |
| 100 ms | 0–7 | 16 | 345 ms | 21,184 ms | 20,839 ms |

Of the tied visits, 21,318 have identical results and 4,242 differ only in the final distance to the room centre. The maximum measured distance stays under 309 mm. The target room centre is 250 mm from the last navigation cell. The visitor checks the route’s arrival flag, a separate 800 mm room tolerance and grounded, legal footing throughout movement.

## Changing one step

The [earlier](before-probe.json.gz) and [current](after-probe.json.gz) probes take the 99 and 100 ms schedules for Cyan 5. They replace one interval at a time, including unchanged controls. The reference steps are zero-based. For starting phase *p*, change step *reference − p* to keep it on the same part of the cycle. Each of 18 steps has 15 durations across the two schedules, eight phases and two headings. The unchanged intervals reproduce the corresponding repeating visit.

| Reference steps | Visits | Earlier | Same time | Later |
|---|---:|---:|---:|---:|
| Approach at 199, 201, 203, 204, 205, 207, 209 | 3,360 | 828 | 2,408 | 124 |
| Stairs at 401, 403, 405, 407, 409, 411, 417, 419, 425, 427, 429 | 5,280 | 4,632 | 648 | 0 |
| Total | 8,640 | 5,460 | 3,056 | 124 |

Windlass clears 76 of 96 existing wall contacts. All 36 at wall 20 and 40 of 60 at wall 40 disappear. No previously clear visit picks up a contact and all cell plans match. Two conditions still brush wall 40 with unchanged arrival times.

* On the 100 ms clock, replacing step 199 with 16 ms retains the contact in all 16 visits.
* On the 99 ms clock, replacing step 209 with 70 ms retains it for phases 2 and 3 in both headings.

The largest saving is 540 ms when step 429 changes to 80 ms on the 100 ms clock. All 124 slower visits lose one cycle, with no wall contact on either build. On the 99 ms clock, 60 lose 344 ms at reference 199, 201, 207 or 209. On the 100 ms clock, 64 lose 345 ms at 199 or 201. The `slowerOrTouchedProbes` list in [the comparison](comparison.json) gives the exact starts, replacements and times for all 144 cases.

## Controls

* [Eyelet](before-stress.json.gz) and [Windlass](after-stress.json.gz) agree on 2,048 arrival clocks and cell plans for both lofts under four repeating schedules. Both are contact-free. Only the final distance changes in 32 visits, all on Cyan 2 and Cyan 7.
* The [earlier](before-vary.json.gz) and [current](after-vary.json.gz) replays keep all 3,456 historical arrival clocks and plans with zero contacts. Final distances differ in 136 visits. The six replacement windows use the same [Bluewake reference steps](../../breakwater/traces/before-stress.json.gz) and nine durations for 64 eastern visits.
* The [60 Hz receipts](regular.json) reproduce all 20,554 eastern movement samples in the [Keelturn recording](../../keelturn/traces/after.json.gz) after updating the publication and map identifiers.

The suites overlap. The driver verifies the shared 71 ms cases in the eastern grid, reconstructs elapsed milliseconds and checks each recorded contact time.

## Local CPU timings

Four fresh .NET processes ran on logical CPU 4 in Eyelet, Windlass, Windlass, Eyelet order with tiered compilation off. Each process warmed up for four rounds and recorded 13 more. Each round ran every seat on each loft at 60 Hz and on the three repeating clocks with the named second interval. Each cell shows the two process medians in nanoseconds per steering call.

| Clock | East Eyelet | East Windlass | West Eyelet | West Windlass |
|---|---:|---:|---:|---:|
| 60 Hz | 98.526 / 97.879 | 99.830 / 98.959 | 95.694 / 95.137 | 96.444 / 95.339 |
| 71 ms | 204.795 / 201.404 | 204.858 / 202.796 | 179.390 / 180.503 | 181.925 / 181.265 |
| 90 ms | 213.383 / 211.729 | 219.426 / 215.010 | 191.947 / 191.157 | 194.699 / 193.278 |
| 100 ms | 219.615 / 221.093 | 221.326 / 221.675 | 199.189 / 194.461 | 197.798 / 199.397 |

Steering allocated zero managed bytes and the timing visits recorded zero contacts. The eastern 100 ms clock used 7,165 calls across 16 seats, down from 7,173. Call counts held steady on the other clocks. Windlass took slightly longer per call on most eastern samples. These local timings cover bot steering in isolation. Planning and movement have separate timers in the [raw batches](bench.json.gz).

## Reproduce

From the repository root, Python 3.10 or newer can verify the saved data offline.

```text
python -B -X utf8 game/qa/windlass_sweep.py verify
```

A fresh run needs the .NET 10 SDK and the Eyelet and Windlass server publication directories, including their web assets. The timing step also needs Python’s `psutil`. Choose an available logical CPU in place of 4 if needed. Run on an idle machine.

```text
python -B -X utf8 game/qa/windlass_sweep.py before .local-check/eyelet-live
python -B -X utf8 game/qa/windlass_sweep.py after .local-check/windlass-live
python -B -X utf8 game/qa/windlass_sweep.py compare
python -B -X utf8 game/qa/windlass_sweep.py bench .local-check/eyelet-live .local-check/windlass-live 4
python -B -X utf8 game/qa/windlass_sweep.py seal .local-check/windlass-archive
python -B -X utf8 game/qa/windlass_sweep.py verify .local-check/windlass-archive
```
