# Salt Archive · Earlier braking at the shared cell

Private follow-up to [the crossing release study](../salt/README.md). Both options clear the six misses in each planning order, using the same neutral input and projected release as the radius trial. No additional stops, changes in route plans or changes in wall contact steps appear in these samples.

## Why the 100 ms step matters

A6 departs at 2,628 ms. The restoration clock is [3,71,36,99,5,43,2,54] ms. Replace the 60 Hz interval at step 409 by 100 ms. In both planning orders the prior brake starts after this long step and leaves 160.30 ms inside the 900 mm footprint threshold.

| Rule | Neutral input from step | Resume | Minimum center gap | A1 delay vs unchanged |
|---|---|---|---|---|
| Unchanged | — | — | 402.57 mm | — |
| Prior radius trigger | 410 | 421 | 623.97 mm | 233.33 ms |
| Look ahead | 404 | 410 | 1,444.22 mm | 250.00 ms |
| Require urgent braking | 406 | 410 | 1,317.42 mm | 216.67 ms |

The two variants first test the original trigger. If it misses and actors are 0.9–3.2 m apart, advance separate copies of each actor’s current commands to 99 and 100 ms. Use the last millisecond to estimate both velocities and repeat the crossing test on those endpoints. **Ahead** accepts that forecast. **Urgent** also requires A1’s estimated stopping point after the projected step to come within 960 mm of A6’s projected line. Neither branch sees the upcoming interval or future steering. The urgency estimate assumes an unobstructed stop.

## Controls and costs

- [252 single-step changes per order](stress.json.gz) cover steps 405–425. Both options clear 168 of 168 triggered visits with A1 planning first and 252 of 252 in reverse order. A1 first still has 84 untriggered overlaps. Against the prior radius trigger, A1 can arrive 50 ms later with ahead and 83.33 ms later with urgent. Against unchanged movement both add up to 450 ms.
- [84 earlier changes per order](extended.json.gz) cover steps 398–404 because the first brake moved. The 56 and 84 activated visits respectively all clear. No overlap lasts longer in either sweep.
- [2,735 controls per order](schedules.json.gz) include all 25 simultaneous starts. Eight visits trigger. None of the simultaneous starts do. In the [1,505 departure sweep](extra.json.gz) the same 614 and 694 visits trigger. Against radius, ahead adds 16.67 ms at most and reduces aggregate arrival time by 1,166.67 and 1,433.33 ms. Urgent adds 166.67 ms in aggregate per order. The worst skipped approach is still 473.09 mm at 2,640 ms on [54,2,43,5,99,36,71,3].
- [Comparison](comparison.json) records scans, trigger and release steps, travel time and close intervals. Each scan uses four native projections. Ahead adds 96,844 and 86,784 scans to the fine sweep. CPU time for these two strategies was not measured.

Keep this private. **Next test** two successive intervals at steps 403–404, first 75 then 100 ms and then the reverse. Retain the 409→100 ms case, both planning orders and the simultaneous starts. The current evidence covers isolated interval changes around the crossing.

## Reproduction

Use the same published build as the release study. The driver matches the prior movement and radius records before scoring each existing schedule. It records any changed contacts, reservations or plans separately. Prefix windows use the same independent native sampling. The final command reads checked-in files offline.

```powershell
python -B game/qa/loomshade_brake.py capture .local-check/twinfoil-live .local-check/loomshade-brake
python -B game/qa/loomshade_brake.py seal .local-check/loomshade-brake
python -B game/qa/loomshade_brake.py verify
```
