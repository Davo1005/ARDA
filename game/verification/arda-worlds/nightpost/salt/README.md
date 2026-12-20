# Salt Archive · A6 brakes before the long update

**Private replay only.** Neither the server nor the game uses these policies. The [Quilltip prediction](../../quilltip/salt/README.md) still let A6 close on A1 when A6 left at 1,700 ms and steps 336 and 337 lasted 100 and 75 ms. Both planning orders reproduce the [same result](focus.json.gz).

| Decision | Brake | Resume | Minimum center separation | Time below 900 mm | A6 arrival |
|---|---:|---:|---:|---:|---:|
| Quilltip | 337 | 362 | 778.44 mm at 347 | 319.47 ms | 11,041.67 ms |
| Anticipate stopping distance | 333 | 361 | 1,206.80 mm at 386 | 0 | 11,175 ms |

A1 arrives at 11,691.67 ms either way. Just before 336, A1 and A6 need 95.46 and 300 mm to coast to a stop under neutral input. With 100 ms at their current velocities before both brake, the predicted center gap is only 765.16 mm. The first warning comes earlier, when this estimate falls from 945.94 to 892.75 mm on step 333. See [decisions and totals](comparison.json).

The new check requires a shared route point, a direction cosine of at least 0.95, leader speed of at least 0.75 m/s and a faster follower at 4 m/s or above. It compares projected stopping points after a fixed 100 ms reaction interval. Each braking distance is speed squared divided by twice the game’s deceleration, with loadout scale applied. This is an estimate. Only A6 receives neutral input. A1 continues steering and neither actor sees future inputs or clocks. The previous forecast stays available if this check misses. All variants keep the existing 250–600 ms clearance rule with release checked at update boundaries.

## How much clearance is enough?

Counts below are per planning order. The [222 original pairs](stress.json.gz) start at steps 330–366. The [432 extra pairs](grid.json.gz) use every ordered pair of 2, 16, 40, 67, 95 and 100 ms at steps 328–339. Both grids resample the real movement code within each update after the goal is restored. Wall contacts are tracked separately from proximity.

| Rule | Original misses | Extra misses |
|---|---:|---:|
| Quilltip (`soon`) | 8 | 43 |
| Center distance (`stop`) | 0 | 2 |
| Distance along A6’s heading (`along`) | 0 | 0 |
| Center distance without forecast fallback (`lean`) | 3 | untested |

At step 330 with 95/95 or 95/100 ms, the [remaining two misses](margin.json) have only 842.1 mm of projected forward headway at 331 despite 903.7 mm between projected centers. Braking on 331 instead of 332 gives 1,162.59 mm of actual separation. Adding a 60 or 120 mm buffer also clears these two cases. The longitudinal rule cleared both full grids. Minimum gaps are 1,104.57 and 1,101.75 mm. A6 finishes later on 75 and 244 runs respectively, by up to 133.33 ms.

Both orders also replay [2,735 historical](all.json.gz), [1,505 edge](edge.json.gz), [1,005 early](early.json.gz), [360 paired](pairs.json.gz), [336 single](single.json.gz) and [six stationary](idle.json.gz) controls. Compared with Quilltip, the longitudinal rule adds no stops to previously unbraked visits. A1 arrivals, routes, reservations and wall contact steps match. All paired controls clear, including 2,640 and 2,750 ms. No brake starts during the stationary hold. Historical controls record every update endpoint after destination restoration, with extra within-step samples starting at activation. Early departures have full probes from restoration.

**Next test the 1 ms boundary.** The early set retains 557 and 546 overlaps without a follower stop. At 60 Hz in either order, moving departure from 1,628 to 1,629 ms shifts the closest approach from 381.15 mm on step 346 without braking to 956.20 mm at 334 after braking on 332. Both retry on step 231 with shared cell 46838. Trace the input and alignment limits on this boundary before considering wider intervention.

## Cost and replay

Each [timing run](timing.json.gz) rotates the four rules on one logical processor over 22 visits, keeping 20 repetitions after four warmups. A [separate pass](profile.json.gz) times the follower check. Trip timing excludes traces, substep probes and A6 continuation beyond A1 arrival. Other browser work could have affected the initial run. On the [repeat run](repeat.json), median trips were 558.35 µs for Quilltip and 571.25 µs for the longitudinal rule. Their 95th percentiles were 823.4 and 879.7 µs. The median paired increase was 4.95 µs. Follower checks rose from 23.15 to 25.50 µs with the same median allocation of 12,288 bytes per trip.

Run with Python and the matching .NET SDK from the checkout. The final two commands verify the archives offline against the previous release.

```text
python -B game/qa/nightpost_salt.py capture .local-check/quilltip-live .local-check/nightpost-salt
python -B game/qa/nightpost_salt.py timing .local-check/quilltip-live .local-check/nightpost-salt
python -B game/qa/nightpost_salt.py seal .local-check/nightpost-salt
python -B game/qa/nightpost_salt_margin.py capture .local-check/quilltip-live .local-check/nightpost-salt
python -B game/qa/nightpost_salt.py repeat .local-check/quilltip-live .local-check/nightpost-salt
python -B game/qa/nightpost_salt.py verify
python -B game/qa/nightpost_salt_margin.py verify
```
