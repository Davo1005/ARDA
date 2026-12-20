# Salt Archive · A6 catching up behind A1

Private replay against Reedwax. A1 and A6 use normal steering and physical braking. The [previous 500 mm warning](../../reedwax/salt/README.md) covers approaching crossings. This test asks what happens when A1 slows for a turn with A6 following in the same direction.

## Who should yield?

A6 leaves for (20, −6) at 2,750 ms. A1 resumes its trip to the shelf at 2,800 ms with [1,100,1,100] ms updates, then 60 Hz. Replace steps 405–406 with 75 and 100 ms. Planning A1 first puts both paths through cell 46546. At step 400 A1 moves at 1.908 m/s and A6 at 5.407 m/s. A1 keeps steering. A6 receives neutral input for a bounded interval. A1 still arrives at 11,077 ms.

| [Focus replay](focus.json.gz) | A6 resumes | Minimum center gap | A6 delay |
|---|---|---|---|
| Earlier crossing rule | — | 228.61 mm | 0 |
| 250 ms stop | 407 | 909.93 mm | 416.67 ms |
| Project release | 407 | 909.93 mm | 416.67 ms |
| Wait for lateral clearance | 428 | 1,504.18 mm | 766.67 ms |

The new test runs only when the crossing warning is inactive after a retry with a shared cell. A1 must move at 0.75–2 m/s, A6 at least 4 m/s. Direction cosine must reach 0.95. A1 must lead by 0.9–2.5 m along A6’s heading with lateral separation at most 0.9 m. Both must be near the same shared point. Projection uses the [prior 420 ms forecast](../../loomshade/salt/README.md). Lateral clearance waits for 0.96 m perpendicular to the original heading, capped at 600 ms.

## What persists

The [360 paired clocks per order](pairs.json.gz) include the 2,640 ms approach. The earlier rule already clears that crossing. The 250 ms stop and lateral clearance both clear 72 of 72 activated visits with A1 first and 69 of 69 with A6 first. Projecting a release misses ten and fourteen respectively. With fixed duration, one activated approach has only 8.6 mm beyond the 900 mm footprint threshold. All three policies preserve A1 arrival, route plans, reservations and wall contact steps. A6 can arrive up to 533.33 ms later with fixed duration and 816.67 ms later with lateral clearance.

[Three missed simultaneous departures](miss.json.gz) still overlap when A6 plans first. At steps 399–400 with 75/100 ms, A1 stays just above the speed limit for detection before turning away. A second pilot replaces that upper limit with half the trailing speed and retains the 250 ms stop. This clears all paired clocks in both orders. In the [1,505 departure sweep](edge.json.gz) it also clears 325/250 more visits than the earlier crossing rule. Each order still has 405 overlaps. [336 isolated step changes](single.json.gz) per order also pass without overlap under the second pilot.

[Stationary controls](idle.json.gz) deliberately release one actor’s input at steps 392–414. Each of twelve visits has at least seventeen steps at zero speed. No new brake fires during that pause. Three relative-speed brakes occur only after movement resumes. No extra stop is applied to a previously clear visit in these samples.

**Keep this private.** Of the [2,735 historical visits per order](all.json.gz), the relative-speed pilot intervenes but fails to clear the [1,700 ms departure](residual.json.gz) at 60 Hz. Brake 338 releases at 353. At step 366 the minimum reaches 589.18 mm, up from 384.24 mm. A6 loses 300 ms and still spends 205.08 ms inside 900 mm. Next check lateral clearance and measured heading at release in this case, preserving the stationary tests.

## Measurement and reproduction

[Comparison](comparison.json) uses the prior native movement prefix samples and checks earlier schedules against Reedwax. Changed samples use the same grid of at most 0.0625 ms with boundary refinement. A6 finishes the selected later trips after A1 stops. Post-arrival checks use full-step endpoints only. Equal booking and contact lists are stored once, with changed relative-speed results under `ratio`. Tape rows follow [Twinfoil](../../twinfoil/salt/README.md). Follower journal rows give step, start ms, leader and follower speeds, lateral offset and neutral-input flag.

[Timing](timing.json.gz) and [instrumented checks](profile.json.gz) cover 400 trips per rule after four warm-up rotations. The fixed stop’s checks cost 5.9 µs median per trip. Paired median trip differences from the earlier crossing rule range from −0.85 to +1.8 µs amid scheduling noise. Timing ends at A1 arrival and excludes independent scans and the trailing trip extension. The relative-speed variant was not timed.

Run from the repository root. The last command works offline.

```powershell
python -B game/qa/sealcut_salt.py capture .local-check/reedwax-live .local-check/sealcut-salt
python -B game/qa/sealcut_salt.py timing .local-check/reedwax-live .local-check/sealcut-salt
python -B game/qa/sealcut_salt.py seal .local-check/sealcut-salt
python -B game/qa/sealcut_salt.py verify
```
