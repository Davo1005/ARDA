# Salt Archive · published reference

These [measurements](regression.json) use the [Glasswing publication](../../glasswing/checks/README.md) before the Undertow trial. The [visitor](../../../../qa/undertow_checks.cs) calls the released steering directly. The server, client manifest and map revision must match the recorded Glasswing build. The private return variants are measured separately.

## Amber 1

The only contact in 256 shelf orders came on Amber 1’s first trip. It touched shelf 19 on step 47. The shelf circuit checks for a new plan every 24 updates. It replanned at step 121 and finished at 606. With the same eastward gaze and a check every update, the new plan became available on step 108 and the bot finished 13 steps sooner. Keeping the 24-step cadence but allowing the gaze to follow movement gave the same 606-step result.

| Clock | Order and gaze | Arrival step | Steering ns per step | Planning µs per call |
|---|---|---:|---:|---:|
| 20 Hz | Hold the shelf order, east | 178 | 141.89 | 18.48 |
| 20 Hz | Return, east | 136 | 169.16 | 12.62 |
| 60 Hz | Hold the shelf order, east | 593 | 104.27 | 22.30 |
| 60 Hz | Return, east | 442 | 93.07 | 13.63 |
| 60 Hz | Check every 24 steps, follow movement | 606 | 98.57 | 22.65 |
| 60 Hz | Check every 24 steps, east | 606 | 99.44 | 20.44 |

Return asks for spawn at 1,300 ms and restores the shelf order at 1,350 ms. Both return paths, contacts and plan indices match [Leafpress](../../leafpress/routes/README.md) with released steering. Every row had one contact. The report records planning offsets from zero and counts contact and arrival steps from one.

Each row uses 32 warmups and 11 batches of 16 visits with tiered compilation off. Steering allocated zero managed bytes in all measured batches. Stopwatch overhead and machine load affect these local medians. Planning, steering and movement are separate calls.

## Other controls

- Both teams reached all nine cover points and both ramps. The 80 fixed visits and 16 pursuits had no wall contacts. Standing and crouched circuits covered 104 routes, 12 room entries, 24 deck crossings and 32 door returns. The two patrols completed 98 legs. All 48 shelf rays matched.
- The 128 races split 59 first entries for Cyan, 68 for Amber and one tie. Holding the first arrival changed four later sight windows. All ten native records and 23,366 movement samples matched Leafpress after removing publication identifiers. [Pinwing’s recorded revision change](../../pinwing/checks/regression.json) includes the shared depot renderer. The Salt Archive layout and world scripts also matched in a direct comparison of the two local publications.
- The 92,160 moving sight decisions included 34,860 clear lines. All 4,060 browser masks matched [the earlier checks](../../leafpress/checks/README.md), including two WebGL observations showing equipment alone. Of 124,696 sampled stationary shots, 448 in each uniform fixture dealt damage. The mixed and isolated tests for Cyan 5 against Amber 8 and both Cyan 8 / Amber 8 directions recorded none. The sight and damage drivers used Glasswing for both inputs. Prior evidence provides the independent comparison.
- Keyboard and touch reached all five walk stops, resumed from the journal and survived reload. Ambience and footsteps started off. Saved choices, footsteps alone, turning in place, muting, hiding the page and closing the waiting room passed.

## Repeat

Run the [checker](../../../../qa/undertow_checks.py) from the repository root with the recorded Glasswing build, Python 3.10+, Playwright, Pillow, Chrome and the .NET 10 SDK. It uses a fresh local database on port 7275.

```powershell
python -B game/qa/undertow_checks.py .local-check/glasswing-live .local-check/undertow-qa-repeat
```

The output is `regression.json` under the scratch directory. Use `--stage capture`, `--stage clock` and `--stage verify` in that order to separate the timing run.
