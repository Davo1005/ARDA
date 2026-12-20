# Salt Archive · A6 resumes before A1 turns

Private movement replay against Sealcut at `87287fbf`. No change to the game. The [previous trial](../../sealcut/salt/README.md) found a miss even with both players following the same route through a shared cell. The [comparison](comparison.json) records both planning orders.

## A6 departs at 1,700 ms

At 60 Hz, A6 brakes on step 338. On 353 A1 has slowed to 0.968 m/s and leads by 1.058 m along A6’s original heading. Only 381 mm separates their paths laterally. Releasing A6 now puts their centers within 900 mm for 205.08 ms. The closest approach occurs at step 366. At 362 A1 is already moving at 4.912 m/s, enough to clear this turn. Both orders reproduce the [same track](focus.json.gz), including A1 arriving at 11,783.33 ms.

| A6 release | Step | Minimum gap | A6 arrival |
|---|---:|---:|---:|
| Sealcut 250 ms | 353 | 589.18 mm | 10,816.67 ms |
| Fixed 400 ms | 362 | 974.21 mm | 10,966.67 ms |
| Lateral clearance or 600 ms | 374 | 974.21 mm | 11,166.67 ms |
| Headway or clearance or 400 ms | 362 | 974.21 mm | 10,966.67 ms |

All four rules use Sealcut’s relative speed trigger. A6 receives neutral input for at least 250 ms. Clearance needs 960 mm perpendicular to the initial A6 heading. The headway option also accepts a 1.5 m lead. The clearance timer expires here with 905 mm lateral separation. Durations are checked when choosing the next input and can exceed the cap by one update.

## Coverage per planning order

The [early sweep](early.json.gz) spans every millisecond from 1,600 through 1,800 with five clocks each. The [stress set](stress.json.gz) replaces two consecutive updates at steps 330–366 on the 1,700 ms run. The clocks use 1/100, 33/75 and 75/100 ms in both sequences.

| Visits | A6 brakes | 250 ms misses | Fixed 400 | Clearance | Headway |
|---|---:|---:|---:|---:|---:|
| 1,005 early | 338 | 295 | 51 | 0 | 158 |
| 222 stress | 196 | 189 | 18 | 13 | 18 |

Misses above count activated stops only. There are also 557 and 546 early overlaps without a stop, plus 26 per order under stress. Clearance delays every activated early arrival by up to 350 ms. Stress waits reach 641.67 ms. On all thirteen clearance misses the closest point falls **during** braking. For steps 333–334 at 100/1 ms, all four policies reach 835.12 mm.

Replaying [2,735 historical](all.json.gz), [1,505 edge](edge.json.gz), [336 single changes](single.json.gz), [360 pairs](pairs.json.gz) and [six stationary](idle.json.gz) visits per order preserved plans, bookings, wall contacts and A1 arrival against Sealcut. All pairs including 2,640 and 2,750 ms clear under every policy. Clearance costs up to 366.67 ms there. No A6 brake starts during steps 392–414 of stationary tests. Three start after motion resumes. No stop occurs on a previously clear visit under the earlier crossing-only comparison. Samples test planar center distances with repeated partial physics updates through A1 arrival. A6 finish is measured separately.

## Can the brake start earlier?

A separate [100 ms projection](start.json) holds current inputs and estimates end speeds from projected positions at 99 and 100 ms. It checks both actors moving, a shared point and convergence before a clearance hold. On 333→100/1 it advances braking from 338 to 334 and raises the minimum to 1,053.07 mm. Across the [full replay](start.json.gz) all 222 stresses now trigger and eight per order still go below 900 mm. This variant measures step ends plus partial updates from activation. It changes A1 arrival on 26 visits per order and can delay A6 by 650 ms against clearance. Plans and wall contact steps remain unchanged.

**Keep private.** Next test braking distance just before step 336 with 100/75 ms. Brake 337 still gives only 778.44 mm inside step 347, well before release 362. Retain both orders and stationary controls. This extra prediction has no timing result yet.

## Replay

Run from the checkout with Python and the matching .NET SDK. Offline verification also reads the linked historical archives.

```text
python -B game/qa/quilltip_salt.py capture .local-check/sealcut-live .local-check/quilltip-salt
python -B game/qa/quilltip_salt.py timing .local-check/sealcut-live .local-check/quilltip-salt
python -B game/qa/quilltip_salt.py seal .local-check/quilltip-salt
python -B game/qa/quilltip_salt_start.py seal .local-check/quilltip-salt
python -B game/qa/quilltip_salt.py verify
python -B game/qa/quilltip_salt_start.py verify
```

[Trip timing](timing.json.gz) and [separate check timing](profile.json.gz) use one logical CPU, rotating four rules with four warmups then 20 measured passes over 22 visits. Median trip times range from 547.5 to 551.5 µs and checks from 6.0 to 6.1 µs. The trip excludes partial probes, recording and the A6 continuation after A1 finishes. Paired median shifts under 2 µs give no reliable speed advantage.
