# Salt Archive · Crossing release

Private QA only. A1 resumes its shelf trip at 2,800 ms as A6 heads for (20, −6). [Twinfoil](../../twinfoil/salt/README.md) traced the crossing to a shared cell at (26.8, 2.4). This experiment replays the published server and changes only a test actor’s movement input. Distances are horizontal center gaps. Under 900 mm the two player footprints overlap.

## Which condition lets A1 move again?

The [focus replay](focus.json.gz) shows why 170 ms fails. At release A6 is still 911 mm short of the shared cell at 2,734 ms and 1,011 mm short at 2,750 ms. Both schedules use [1,100,1,100] ms updates at restoration and return to 60 Hz before the crossing.

| Private rule | A1 plans first, 2,734 ms | A6 plans first, 2,750 ms |
|---|---|---|
| Unchanged movement | 150.9 mm | 214.5 mm |
| Fixed 170 ms stop | 894.9 mm, +250 ms | 824.4 mm, +250 ms |
| Wait until A6 passes the cell by 450 mm | 1,591.5 mm, +483.3 ms | 1,591.5 mm, +500 ms |
| Project an immediate release | 965.3 mm, +266.7 ms | 965.3 mm, +283.3 ms |

Delays are measured at A1 arrival against the unchanged trip. The occupied-cell test projects the actual displacement onto A6’s direction at the trigger. Projection waits at least 100 ms for braking, then samples both actors’ current commands every 10 ms through 420 ms on copies of native physics. Release requires all sampled gaps to reach 960 mm. The extra 60 mm allows for 5 ms of closing at 12 m/s between samples. Future steering can still change. Both rules have a 600 ms cap.

## Coverage and trade-offs

The first two alternatives retain Twinfoil’s trigger. The radius variant uses projected release and accepts a predicted gap up to one player radius (450 mm) instead of 400 mm. Both projected positions must still pass within 400 mm of the same reserved point. In each planning order, the [2,735 controls](schedules.json.gz) reproduce native and fixed-stop results. The radius variant clears eight visits, including one extra, and leaves all 25 simultaneous starts unchanged.

| [1,505 A6 departures per order](extra.json.gz) | A1 first cleared / triggered | A6 first cleared / triggered | Worst A1 delay |
|---|---|---|---|
| Fixed stop | 498 / 555 | 514 / 635 | 250 ms |
| Occupied cell | 555 / 555 | 635 / 635 | 500 ms |
| Projected release | 555 / 555 | 635 / 635 | 283.3 ms |
| Radius trigger and projection | 614 / 614 | 694 / 694 | 283.3 ms |

At 2,628 ms with [3,71,36,99,5,43,2,54] ms updates, the first trigger misses a 402.7 mm approach. The radius variant restores 1,013.2 mm at +150 ms. It still leaves 792 and 717 visits with overlap. The smallest remaining gap is 473.1 mm at 2,640 ms on the reversed burst. Every applied intervention delays A1. All comparisons preserve routes and wall contact steps for both players.

## What breaks the projection

[Single-update tests](stress.json.gz) replace one interval at steps 405–425 by 1, 33, 75 or 100 ms at each of the three highlighted departures. In 252 trials per order the radius variant clears 162 of 168 interventions and 246 of 252 in reverse planning order.

**Keep this private.** The same six failures per order occur at 2,628 ms when a 75 or 100 ms step at 406–409 delays the trigger. In the worst trial, step 409 lasts 100 ms. Braking starts at 410. The minimum at 414 is 624.0 mm. All 160.3 ms of overlap elapse before release at 421. Next test whether forecasting the approach one maximum update ahead gives enough braking distance.

## Reproduction

[Comparison](comparison.json) includes both orders, focus records and the six exceptions. [Timing](timing.json.gz) rotates five rules on one logical processor at 2,734 and 2,750 ms. Five warm-up rotations leave 100 observations per rule pooled across both orders. Median paired trips take 612 µs fixed, 621 µs occupied, 705 µs projected and 711 µs radius. The two projected rules allocate about 76 kB more per trip. These numbers include setup, motion and diagnostics through A1 arrival. They exclude independent gap scans, replay tapes and serialization. Noisy p95 values range from 2.06 to 2.93 ms.

The driver retains Twinfoil’s prefix sampling and [tape format](../../twinfoil/salt/README.md). Decision rows store step, start time in ms, A6 displacement along its crossing direction in m, speed along it in m/s, neutral-input flag and projected minimum in m (−1 if skipped). Repeated outcomes share the baseline contact and reservation lists after equality checks. The final command works offline from the repository root.

```powershell
python -B game/qa/loomshade_salt.py capture .local-check/twinfoil-live .local-check/loomshade-salt
python -B game/qa/loomshade_salt.py timing .local-check/twinfoil-live .local-check/loomshade-salt
python -B game/qa/loomshade_salt.py seal .local-check/loomshade-salt
python -B game/qa/loomshade_salt.py verify
```
