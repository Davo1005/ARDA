# Salt Archive · A one-millisecond departure difference

**Private QA against Nightpost at `dc077af8`.** The game has no new steering rule. Both planning orders reproduce the [same tracks](focus.json.gz). All distances below are between player centers. An overlap means the distance falls below 900 mm.

## Where the paths diverge

A6 leaves at either 1,628 or 1,629 ms, with subsequent updates aligned to 60 Hz. The first waypoint is cell 55165 at (28.8, 14.8). At the end of step 111, A6 is 74.54 or 75.53 mm away. These straddle the 75 mm arrival radius, so A6 advances on step 112 or 113. The later turn begins on 318 or 319. A1 retries on 231 in both orders and shares cell 46838 at (24.4, 3.6).

[Matched controls](marker.json) transfer part of one update to its neighbor while keeping both departure and total pair time fixed. Shortening 111 by two thirds of a millisecond swaps the 1,628 ms outcome. Lengthening it by that amount swaps 1,629. One third of a millisecond never swaps either outcome. Applying the same shifts one step earlier or later leaves the result intact. All 42 controls per order use the [same movement code](marker.json.gz).

Before step 332, A1 moves at 2.120 m/s and A6 at 6 m/s. Their heading cosine first exceeds 0.95 at 0.958. The earlier departure has only 870.34 mm of forward headway, below the 900 mm trigger minimum even though the actual gap is 953.57 mm. The later one has 970.34 mm of headway. Nightpost only brakes in the latter case. The [decision log](comparison.json) includes both headings, current velocities, distances from the shared point and the estimated headway after 100 ms at constant speed followed by braking.

## Which additional check helps?

All trials retain Nightpost’s existing warnings. Each option below only adds a test for a moving follower closing on a slower actor near the same point.

| Additional rule | Brake at 1,628 ms | Minimum at 1,628 ms | Minimum at 1,629 ms |
|---|---:|---:|---:|
| Nightpost (`along`) | None | 381.15 mm | 956.20 mm |
| Center gap as lower limit (`radial`) | 332 | 864.84 mm | 956.20 mm |
| Check the approaching turn (`turn`) | 331 | 909.20 mm | 1,004.73 mm |
| Broader projection (`project`) | 330 | 963.11 mm | 1,074.76 mm |

The turn check accepts current heading cosine of at least 0.90 if holding the already issued inputs for 100 ms predicts a gap below 900 mm and alignment of at least 0.95. At 331 in the earlier departure the prediction is 735 mm with cosine 0.9994. The broader projection accepts any nonnegative current cosine. Neither reads future inputs or clock durations.

**Use the turn check only as a research baseline.** It clears both departures, but the margin at 1,628 is just 9.20 mm. A6 finishes at 11,083.33 ms, 650 ms later than Nightpost. A1 still finishes at 11,783.33 ms.

## Coverage and limitations

Per planning order, the 6,601 [previous visits](../../nightpost/salt/README.md) include 654 paired clock stresses, 2,735 historical trips, 1,505 late and 1,005 early departures, 360 paired controls, 336 single changes and six stationary trials.

- All 654 stresses stay clear. The turn check leaves A1 arrival, wall contacts, plans and bookings unchanged. No extra brake starts during a stationary hold.
- The turn check clears 34 more early visits per order. 523 and 512 visits still overlap outside the trigger. The broader option adds another 29 ineffective stops per order.
- [180 additional clock pairs](jitter.json.gz) per order vary steps 326–335 for both departures. The turn check clears 55 more overlaps, leaving 84. It advances 14 A1 arrivals by up to 233.33 ms. A6 can finish 666.67 ms later. Plans, reservations and wall contacts stay fixed. The broader option clears 74 but leaves ten activated misses.
- **Next check 1,629 ms with 95/100 ms at steps 327–328.** A6 starts braking on 328. The gap reaches 713.43 mm just 69.31 ms into that same update. Check for a warning before 327 while retaining the marker and stationary controls.

Step-end observations are supplemented by partial movement replays through A1 arrival from restoration on early and perturbed clocks, and from intervention on older controls. A6 finish is tracked separately where applicable.

## Evidence and verification

[Replay data](replay.json.gz) holds the server digest, map revision and per-sweep differences against the archived Nightpost `along` outputs. Verification reconstructs the complete measured rows and checks their digests. [Timing](cost.json) rotates the four rules on a pinned logical processor over 22 visits. Each rule has 440 post-warmup trips and a separate pass for the added decision checks. The trip excludes partial replays and A6 travel after A1 arrival.

Median trip times were 603.3 µs for Nightpost and 604.5 µs with the turn check. The median of paired differences was −0.2 µs. Median time in the checks rose from 30.1 to 31.9 µs, with unchanged median allocation. These results do not establish a speed improvement.

Run from the checkout. The final command verifies the archives offline.

```text
python -B game/qa/airwave_salt.py capture .local-check/nightpost-live .local-check/airwave-salt
python -B game/qa/airwave_salt.py seal .local-check/airwave-salt
python -B game/qa/airwave_salt.py timing .local-check/nightpost-live .local-check/airwave-salt
python -B game/qa/airwave_salt.py verify
```
