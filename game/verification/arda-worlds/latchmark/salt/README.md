# Salt Archive · A2 crosses A1’s route

[Comparison and seven longer passes](comparison.json) · [A1 and A2 tracks](focus.json.gz) · [Both planning orders](orders.json.gz) · [Runner](../../../../qa/latchmark_salt.py) · [Native measurements](../../../../qa/latchmark_salt.cs)

**Keep the lateral input private.** In both planning orders it prolonged seven close passes with A2 heading to (16, 5). Counting updates caught only two of them. The largest increase was 18.986 ms, even though both runs ended just two updates below 90 cm. Every bot reached its goal.

## The two flagged passes

A1 heads to (30.5, −2.85), turns back at 2,250 ms and resumes its shelf order at 2,800 ms. A2 starts at (22, 6). Both [Chalkline examples](../../chalkline/salt/disjoint.json) reproduced in both planning orders. When A1 planned the turn, A2 had the same eleven remaining cells in both examples. A1 shared none of them.

| A2 departure | Uneven updates starting at 2,800 ms | End samples below 90 cm | Closest centers | Time below 90 cm after restoration | Full encounter |
| --- | --- | ---: | ---: | ---: | ---: |
| 2,100 ms | 3, 71, 36, 99, 5, 43, 2, 54 ms | 2 → 3 | 770.44 → 769.57 mm | 109.535 → 110.286 ms | 264.107 → 264.858 ms |
| 2,200 ms | 100, 1, 100, 1 ms | 2 → 4 | 767.70 → 684.92 mm | 181.538 → 195.766 ms | 181.538 → 195.766 ms |

The first pair was already close at restoration. They crossed the threshold at 2,645.428 ms and were 778.455 mm apart at 2,800 ms. In the second pair they were still 907.076 mm apart at restoration. They crossed at 2,815.918 ms in the original run and 2,814.420 ms with the pilot. A check of current separation alone would miss that second case.

## Both orders

The driver reruns the [Chalkline traffic matrix](../../chalkline/salt/README.md) using the published player, bot planner and movement engine. It issues the same private sideways input for one update only if the [forecast](../../../../qa/undertow_forecast.cs) triggers and the ally has remaining cells that do not intersect A1’s path. It reverses the order of planning and steering, then moves both players. Each pilot is compared against the **control in its own planning order**.

| Per order | A1 first | Ally first |
| --- | ---: | ---: |
| Paired schedules | 725 | 725 |
| Known, disjoint reservations | 495 | 510 |
| Input applied / earlier arrival / wall contact saved | 430 | 450 |
| Slower arrivals | 0 | 0 |
| Close after restoration, original → pilot | 143 → 88 | 148 → 88 |
| Newly close / cleared | 0 / 55 | 0 / 60 |
| Time below 90 cm increased / decreased | 7 / 76 | 7 / 81 |
| Input applied at simultaneous starts | 0 of 25 | 15 of 25 |

All 725 A1-first controls and the selected pilot results match the earlier records, including the hash of the original selection. The measured time window for each pair ends at the earlier A1 arrival. Withheld inputs produce identical movement on both branches. For these ties the comparison covers that common arrival even if the earlier, unrestricted experiment stopped sooner.

On simultaneous starts A1 sees no reserved cells when it plans first. If the ally plans first, A1 can see that route immediately. At 60 Hz, with A2 going to (16, 5), A1-first keeps the 190.054 ms close pass. Ally-first clears it with the pilot. The change in order can also change the control itself. With A6 going to (20, −6) the 60 Hz control moves from zero to 345.779 ms below the threshold. The pilot is withheld in both A6 runs.

## Estimating time between updates

The [movement engine](../../../../work/full-game/PrismYard.Server/Worlds/MovementPhysics.cs) integrates a velocity ramp and any remaining cruise, then sweeps X and Z. It stores the end state of the update. For each shorter elapsed time the driver independently calls the published `MovementPhysics.Advance` on a fresh copy of the state from the beginning of the update. It uses each player’s actual yaw, movement input and loadout with zero external push. Neither the live actors nor the original steering clock receive these intermediate states.

* At all 1,798,464 measured two-player updates the full-length sample matched both native `Player.Move` results exactly for position, height, horizontal velocity and wall contact sequence.
* A first pass supplies the closest matched end sample. Each actor can move at most 6 m/s on this flat route. The second pass skips a detailed scan when even closing at 12 m/s cannot reach 90 cm or improve the matched minimum. The scan measured 23,729,872 intervals across both orders.
* The grid spacing is at most 0.0625 ms. The driver refines each sampled threshold crossing with twenty bisections using the same native movement call. Minimum distances are sampled. Time below the threshold is the sum of the resulting intervals. For a check, integrating sampled occupancy on grids of at most 1, 0.25 and 0.0625 ms differed from those totals by at most 0.908, 0.204 and 0.057 ms per visit respectively.
* This estimates motion between native update endpoints. A very brief crossing entirely between grid points can be missed. These tests use scripted orders, one teammate, no combat or external impulses, and check planning eligibility at every update. The normal room has its own decision cadence. The 90 cm threshold is two player radii and measures proximity on the same floor. It does not imply a collision response.

The next private test should vary A2’s departure between 2,100 and 2,300 ms while checking whether both players’ intended motions will carry them closer. Keep the simultaneous starts and both orders as controls.

## Reproduction

The offline check uses Python 3.10 or later. Fresh measurements need the matching checkout, a Chalkline publication and the .NET 10 SDK.

```powershell
$script = 'game/qa/latchmark_salt.py'
python -B -X utf8 $script verify
python -B -X utf8 $script capture .local-check/chalkline-live .local-check/latchmark-salt-repeat
python -B -X utf8 $script seal .local-check/latchmark-salt-repeat --out .local-check/latchmark-salt-repeat/review
python -B -X utf8 $script verify --out .local-check/latchmark-salt-repeat/review
```

The two focus cases share identical tracks across planning orders. Each `track` row contains `[step, elapsedMs, A1x, A1z, A2x, A2z]` sampled at most 1 ms apart. Coordinates are meters. Each `spans` entry gives absolute entry and exit times in milliseconds. The reported `minimum` and `atMs` come from the finer grid after restoration. The larger archive keeps route cells, contacts, step-end checks and interval summaries for each visit. In its `windows` records, `elapsed` and `dt` count thirds of a millisecond, while `atMs` and the interval bounds use milliseconds relative to the update start.
