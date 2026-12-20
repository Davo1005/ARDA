# Salt Archive · Two consecutive uneven updates

Private replay using the published Loomshade server. This tests the same [early warnings](../../loomshade/brake/README.md) with the usual movement, route planning, wall checks and first A1 arrival as the cutoff. No game code changed.

## At the crossing

A6 leaves for (20, −6) at 2,628 ms. Restore A1’s shelf destination at 2,800 ms, with [3,71,36,99,5,43,2,54] ms steps then 60 Hz. Override steps 403–404 on both actors. Distances are minimum center gaps. Below 900 mm their footprints overlap.

| Steps 403 / 404 | Native | Radius rule | 100 ms forecast | Urgency check |
|---|---|---|---|---|
| 75 / 100 ms | 401.7 mm | 748.5 mm | 1,095.6 mm | 1,095.6 mm |
| 100 / 75 ms | 401.7 mm | 748.4 mm | 1,092.7 mm | 1,092.7 mm |

Both planning orders agree. The radius rule starts braking at 405. Both warnings act at 404. They eliminate about 128 ms of overlap left by the radius rule. A1 arrives 166.67 ms later than native and 66.67 ms earlier than with the radius rule.

## What changes across schedules

At steps 398 through 409 the [paired replay](pairs.json.gz) tries 1/100, 33/75 and 75/100 ms in both orders. Five starts give 360 visits per planning order. They include the missed 2,640 ms departure on the reversed burst, 2,734 and 2,750 ms on [1,100,1,100], and a simultaneous 2,800 ms departure with no burst. Each visit uses native steering, the radius rule, the 100 ms approach forecast and the forecast with the urgency condition. False stops count activated trips whose original path never overlaps after the restoration.

The radius rule clears 121 of 144 activated visits with A1 first and 193 of 216 with A6 first. Each early warning clears **all 144 and 216 activated visits**, with no extra stops, false stops, wall contact changes or plan changes. Each order still has 144 unaddressed overlaps. Ahead delays A1 by up to 333.33 ms vs native. Urgent adds up to 316.67 ms. Either can add 100 ms vs the radius rule.

[Diagnostic traces](miss.json.gz) explain two misses.

- At 2,640 ms with steps 398–399 at 100/75 ms both orders skip a 471.23 mm approach. The forecast at 400 predicts 470.23 mm within 352.46 mm of cell 45953. The 450 mm trigger rejects that gap.
- At 2,750 ms with A1 first, 75/100 ms at 405–406 leaves 228.61 mm for a visit with 294.91 ms of overlap. All 129 forecasts fail the speed or angle test. At 405, A1’s predicted speed is 0.964 m/s and both move almost parallel. Planning A6 first changes the shared cell from 46546 to 45953 and triggers at 403.

A [second private trial](half.json.gz) relaxes only the projected gap test from 450 to 500 mm. At the 2,640 ms example, ahead now brakes at step 399 and achieves 1,195.56 mm. Each variant clears 72 more paired visits per order with no new false stops or plan or contact changes. The extra A1 delay reaches 266.67 ms vs the original warning. [Changes on prior schedules](changes.json.gz) give nine cleared visits in the 2,735 controls and 676 and 756 in the 1,505 departure sweep for each strategy. The isolated perturbations gain no additional clearances. This wider trial was not timed.

**Keep the warnings private.** The 500 mm trial still leaves 72 overlapping visits per order. Next test the 2,750 ms case by checking whether A1’s projected slowing puts it directly in A6’s path. Keep stationary and simultaneous departures as controls.

[Prior controls](confirmed.json.gz) repeat 2,735 visits, 1,505 departure tests and 252 + 84 isolated changes per planning order. These sets include common schedules. Capture checks all new records against Loomshade before saving compact digests. The offline check rebuilds those digests from the archived records. [Comparison](comparison.json) retains the reference 409→100 ms result and intervention, overlap, route, wall contact and arrival counts. [Focus tapes](focus.json.gz) use the [documented layout](../../twinfoil/salt/README.md).

## Cost

[Whole trips](timing.json.gz) and [instrumented warnings](profile.json.gz) run separately on one logical processor. Each uses all five starts, both planning orders and both 75/100 ms sequences at 403–404. Rotate all four rules 24 times and discard the first four cycles, leaving 400 trips per rule. Whole trips include routing, movement and basic diagnostics. Prefix scans, tapes, A6 completion and output are excluded. The warning clock includes timer overhead and rejected range tests. A full scan advances four copies of native movement.

The median time spent inside warning checks per trip is 40.75 µs for ahead and 39.55 µs for urgent. Each full scan allocates 512 bytes. Median paired differences in total trip duration vs radius are +9.6 and +29.4 µs, with p95 differences of +208.6 and +222.4 µs. Durations include scheduling noise. The warning-only measurements and paired differences answer different questions.

## Reproduction

Run from the repository root against the same publication. The last command works offline using only checked-in records.

```powershell
python -B game/qa/reedwax_salt.py capture .local-check/loomshade-live .local-check/reedwax-salt
python -B game/qa/reedwax_salt.py timing .local-check/loomshade-live .local-check/reedwax-salt
python -B game/qa/reedwax_salt.py seal .local-check/reedwax-salt
python -B game/qa/reedwax_salt.py verify
```
