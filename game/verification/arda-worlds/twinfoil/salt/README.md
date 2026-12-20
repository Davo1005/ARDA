# Salt Archive · A6 crossing at the shelf

Private movement study against the Sealwake server. Both actors use the published `BotRoute` and `Player.Move`. The trial sends an optional neutral input to A1 for a bounded time. No steering, collision, routing or reservation change ships with this study.

## Where the paths cross

A1 starts at (18, 5), aims for (30.5, −2.85), turns back at 2,250 ms and resumes at 2,800 ms. A6 leaves at 2,700 ms for (20, −6). At 60 Hz both planning orders give identical motion. Shared route cells represent intentions. The actors occupy different places when the plans are made.

| A1 planning step | Shared cell | Center in m | Closest A1 step end | Closest A6 step end |
|---|---|---|---|---|
| 169 | 44765 | (26.8, 0.8) | 483, 923.4 mm away | 446, 16.5 mm away |
| 230 | 45953 | (26.8, 2.4) | 432, 17.6 mm away | 430, 21.3 mm away |

Contact 178 leads to the retry at 230. A6 turns along decreasing Z at 393. A1 turns toward increasing X at 407 and back toward decreasing Z at 453. The closest **step end** is 431 at 121.529 mm. The minimum sampled within step 432 is **121.090 mm** at 7,184.498 ms, 1.164 ms into that step. Separation stays below the 900 mm sum of player radii from 7,079.916 to 7,301.164 ms. The server permits this overlap. Wall contacts and passability are measured separately.

## Four experiments

The watch starts on a retry with shared cells after A1 restores its destination. Each later replan replaces that watch. Once both actors have steered, compare current velocities when the centers lie within 3.2 m and relative speed is at least 1 m/s. Project closest approach over the next 420 ms at constant velocity. Release A1 input at most once per trip, with its original yaw and normal braking. The trigger uses no future plans, clock intervals or measured trajectories.

| Rule | Selection | Requested hold | Focus neutral steps | Minimum | A1 delay |
|---|---|---|---|---|---|
| any | Predicted gap below 900 mm | 210 ms | 413–425 | 1,303 mm | 283.33 ms |
| cross | Also both speeds ≥2 m/s and absolute heading cosine ≤0.4 | 210 ms | 413–425 | 1,303 mm | 283.33 ms |
| cell | Also predicted gap ≤400 mm and both projected feet within 400 mm of the same shared center | 170 ms | 416–426 | 1,172 mm | 250 ms |
| brief | Same cell test | 130 ms | 416–423 | 961 mm | 200 ms |

A1 arrives at 11,083.33 ms without intervention. Input resumes on the first update after the hold expires. A6 reaches the destination at 12,233.33 ms in all five focus runs. For this tail only, keep A1 at the recorded endpoint, let A6 finish its existing plan and check each remaining step end for wall contact and at least 1.2 m separation. All other measurements stop at A1 arrival.

## Checks beyond the example

Each order includes 725 historical visits and both 1,005-case A2 sweeps. Across 2,735 schedules per order the two cell rules clear seven encounters each. They delay exactly those seven arrivals. Plans, shared cells and wall contact steps stay identical for both actors. Broader braking can make things worse. At 2,800 ms with the ally planning first, both broader rules deepen and prolong all five simultaneous A6 encounters.

The additional A6 sweep varies departures from 2,500 to 2,800 ms at 1 ms spacing with five clocks each. Split the update at departure, then return to the 60 Hz grid. The 20 aligned cases per order also occur in the controls and agree on all close intervals, triggers and arrival times. Results below count the full sweep separately.

| First planner | Baseline visits under 900 mm | Triggered | Cleared at 170 ms | Cleared at 130 ms | Lowest triggered gap at 170 ms |
|---|---|---|---|---|---|
| A1 | 1,406 | 555 | 498 | 475 | 894.87 mm |
| Ally | 1,411 | 635 | 514 | 475 | 824.45 mm |

The closest baseline occurs with A6 leaving at 2,729 ms and no burst. Both orders reach **17.281 mm**. The 170 ms release restores 1,035.724 mm of center separation. The 130 ms release leaves 824.450 mm and 84.735 ms inside 900 mm.

All triggered visits in the additional sweep shorten time under 900 mm and delay arrival. **Keep both rules private.** At 2,750 ms, ally first with [1,100,1,100] ms, the 170 ms release still leaves 84.735 ms under 900 mm. A1 first at 2,734 ms on the same clock misses by 5.126 mm. At 2,628 ms on [3,71,36,99,5,43,2,54] ms both skip the 402.688 mm approach. Next compare a release based on actual crossing clearance with the fixed timer. Keep the skipped case and simultaneous departures as controls.

## Evidence and repeatability

[Comparison](comparison.json) summarizes the native runs. [Focus](focus.json.gz) stores both orders and the full trajectories through A1 arrival. Each tape row contains step, time in ms, A1 and A6 X/Z, A1 and A6 velocity X/Z, both yaw values, both cursors and both target cell IDs. Row zero is spawn. [Controls](schedules.json.gz) and [extra departures](extra.json.gz) retain outcomes, reservations and native windows. Equal plans and contact lists are stored once per schedule after comparison. [Timing](timing.json.gz) holds the measured trips.

For every historical baseline, match the earlier schedule, plans, reservations, contacts, end position, time and nearest step end before using its archived native prefixes. For new branches reuse only pre-intervention prefixes, then sample the altered trip independently. Each candidate near interval uses copies of native movement at no more than 0.0625 ms spacing. Refine the 900 mm crossings by 20 bisections and check copied endpoints against the actual movement. Compact windows give step, start in thirds of ms, minimum in m, offset in ms and below-threshold intervals relative to the step. Far distances can be step-end bounds. These samples cover scripted pairs on flat ground and do not establish a universal clearance guarantee.

Timing rotates all five positions across 30 repetitions on one logical processor, discards five warmups and pools both planning orders. It covers setup, routing, both players, wall checks and diagnostics through A1 arrival. It excludes prefix scans, tapes, A6 completion and serialization. Median focus trips ranged from 515 to 564 µs. Native p95 reached 2,981 µs. This noisy run provides no evidence of a speedup.

Run from the repository root with the matching published server and .NET SDK. The final command uses only checked-in files.

```powershell
python -B game/qa/twinfoil_salt.py capture .local-check/sealwake-live .local-check/twinfoil-salt
python -B game/qa/twinfoil_salt.py timing .local-check/sealwake-live .local-check/twinfoil-salt
python -B game/qa/twinfoil_salt.py seal .local-check/twinfoil-salt
python -B game/qa/twinfoil_salt.py verify
```
