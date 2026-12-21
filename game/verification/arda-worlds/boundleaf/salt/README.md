# Salt Archive · A6 crosses behind a slow turn

**Private replay against Airwave at `a57f36ea6`.** The [earlier warning](../../airwave/salt/README.md) misses two visits when A6 departs at 1,629 ms. Steps 327 and 328 take 95/95 or 95/100 ms. In both orders A6 receives neutral input on 328. The closest gap reaches 713.43 mm just 69.31 ms into that update. We measure overlap between two 900 mm footprints separately from wall contacts.

## When to brake

At the start of step 327, A1 is moving at 0.9 m/s almost across the path of A6. A6 moves at 3.963 m/s and the heading cosine is −0.030. The previous turn test needs 4 m/s and a cosine of 0.90. Replaying just 100 ms of the current inputs on copies predicts a gap of 883.96 mm.

| [Private rule](comparison.json) | First brake | Minimum at 95/95 | Minimum at 95/100 | Misses in 180 previous pairs | Misses in 368 new pairs |
|---|---:|---:|---:|---:|---:|
| Airwave (`turn`) | 328 | 713.43 mm | 713.43 mm | 84 | 361 |
| Predict one update (`immediate`) | 327 | 1,108.11 mm | 1,108.07 mm | 6 | 105 |
| Include A6 stopping distance (`coast`) | 326 | 1,104.31 mm | 1,104.26 mm | 0 | 59 |
| Allow 60 mm around the shared point (`reserve`) | 325 | 1,097.91 mm | 1,097.87 mm | 0 | 0 |

All three additions test A1 at 0.75 to below 2 m/s, A6 at 3 m/s or above, and absolute heading cosine at most 0.40. They check the lead, side offset and projected proximity to the same reserved point. The stopping estimate extends the follower’s projected position along its velocity while holding the projected leader position fixed. It never reads a future clock. The leading actor must be within 900 mm of the shared point after the projection. The last rule allows 960 mm. At step 325 this distance is 902.41 mm. The predicted gap is 1,078.04 mm under current input and 812.81 mm after including braking.

For these [two replays](focus.json.gz) A1 arrives at the same times under all rules. A6 loses 16.67 ms with 95/95 and 33.33 ms with 95/100 under each added check.

## Trade-offs

Each planning order uses 6,601 previous visits, 180 pairs near the two departure times, 42 waypoint controls and [368 extra pairs](dense.json.gz). The latter combine 85, 90, 94, 95, 96, 99 and 100 ms at steps 325–328 for both departures, excluding pairs already covered. The following results use the 960 mm shared-point rule.

- All 654 prior paired stress visits remain clear. Plans, reservations and wall contacts match throughout. The first waypoint still flips on the same updates in all 42 controls. Each costs A6 another 16.67 ms. No brake starts during the stationary holds.
- A1 reaches the destination sooner on 14 of 180 and 60 of 368 paired runs, by up to 250 ms. A6 finishes later on 179 and 368 respectively, by up to 683.33 ms.
- Of 1,005 early departures, 463 additional visits clear in each order. Another 60 and 49 overlaps remain outside the trigger. A6 arrives later on 604 visits. Historical controls use endpoints after restoration and within-step samples from activation. Both 95 ms schedules, early departures and paired stresses include within-step samples from restoration.

**Keep the experiment private.** A [separate full replay](residual.json.gz) at 1,400 ms raises the minimum gap from 450.76 to 783.78 mm but lengthens total overlap from 329.81 to 339.11 ms and costs A6 650 ms. The first overlap occurs during the stop. A second follows release on step 352 and reaches its minimum on 368. Next compare a change to the release against moving the first warning earlier, measuring both passages separately.

## Replay

[Compressed changes](replay.json.gz) are relative to the archived Airwave results. Every visit was rerun. The verifier rebuilds the measured rows from their recorded differences and checks full digests. The [cost pass](cost.json) rotates four rules over 22 trips on one logical CPU. It excludes within-step probes, trace logging and A6 continuation beyond A1 arrival.

In 440 measured trips per rule, Airwave and the 960 mm option took a median 568.15 and 570.45 µs. The median of paired differences was +3.25 µs. Median time spent checking the follower rose from 31.85 to 33.00 µs. Both allocated a median 17,408 bytes for these checks.

Run from the checkout. The final command works offline.

```text
python -B game/qa/boundleaf_salt.py capture .local-check/airwave-live .local-check/boundleaf-salt
python -B game/qa/boundleaf_salt.py seal .local-check/boundleaf-salt
python -B game/qa/boundleaf_salt.py timing .local-check/airwave-live .local-check/boundleaf-salt
python -B game/qa/boundleaf_salt.py verify
```
