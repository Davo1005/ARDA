# Leafpress · both approaches to shelf 19

**Reject the western entry.** A1 can walk from its current feet to the western cell. That test does not predict how quickly A1 can turn back to the shelf. The failed variant exists only in the QA harness.

## Published routes

The two publications retain [Rosevault's original results](../../larkstamp/routes/README.md) for the approach from the station, potters’ loop and both return corners. Standing and crouching walks, 1,088 bot orders and 120 poses with six shots apiece match the earlier records. The browser-independent camera sweep uses the published movement module. It does not measure the cost of reading back a rendered image.

The [Salt Archive checks](../../nightferry/routes/README.md) retain 128 moving and held pairs, six one-step windows, four stance and team circuits, 98 patrol legs, 256 shelf orders and 48 boundary rays. All ten native records match after removing publication identifiers. These include 4,216 shot controls per publication. The original A1 shelf approach still touches the corner at step 47 and replans at 121.

## Return experiment

Each of 640 schedules starts at (18, 5) and requests (30.5, −2.85), then spawn, then the original destination again. We use the two clocks, four headings, ten lifetimes and eight gaps from Nightferry. Each schedule starts both from released steering and from the earlier correction for a held order. That correction remains experimental.

* **Adjacent** replaces the first cell 47721 with its immediate western neighbour 47720 at (20.8, 4.8) by trimming one cell from the return plan.
* **Corridor** also allows a longer westward prefix of the same straight run. Both variants require the real planner to have already selected the western cell on this run and a clear sweep from the current feet. Reserved and avoided cells veto the choice. The destination, entry tolerance, physics and cooldown stay fixed.
* All 4,032 runs reach the final requested destination. This includes 192 extra diagnostics on the 64 schedules reversing at 1,900 ms. These expire just the first pending deadline in a separate control. No change is applied on these controls because the original planner already chooses the western entry. Separately, 15 of 21 legal footprint probes have a clear sweep, six fail, and every occupied or avoided entry is refused.

Each row below compares to its own original steering across 640 paired schedules. Every applied change altered the route trace. Unused variants preserved their original plans and movement.

| Starting controller | Variant | Applied | Slower | Faster | Added contacts | Extra plans |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Released | Adjacent or corridor | 112 | 84 | 28 | 56 | 68 |
| Held-order pilot | Adjacent | 192 | 116 | 68 | 60 | 52 |
| Held-order pilot | Corridor | 544 | 316 | 172 | 136 | 108 |

### Why a clear sweep still fails

At 60 Hz, request spawn at 1,300 ms and restore the shelf at 1,350 ms. The held-order pilot already starts within 75 mm of the east cell, so it can immediately aim at X 18.0. The western variant aims at X 20.8 and slows sooner. When planning resumes at offset 102, it is at X 20.8531, Z 4.8110, with residual lateral velocity −0.1549 m/s. The segment to X 24.0, Z 4.8 is clear at the start of step 103. The feet drift below Z 4.8 on step 108. The same sweep fails at the start of step 109, followed by contact on 114 and a fourth plan at 174. Arrival changes from 576 to 593 steps. Released steering completes this schedule in 442 steps.

With orders at 1,250 and 1,850 ms, the extra plan moves from offset 213 to 228 and the held-order arrival moves from 699 to 714. At 1,900 ms the released planner is still in cooldown. Expiring it early changes 60 of 64 arrival times, so those controls cannot stand in for normal steering.

Next, test whether a short prediction from actual velocity at the **second turn** detects the drift before it invalidates the sweep. Retain the western rejection, original cooldown and both fresh and redirected orders as controls.

[Comparison](comparison.json) includes per-clock counts and selected first blocked steps. [Raw trials](anchor.json.gz) retain departure velocities, full cell plans for 60 eastward witnesses, selected movement samples, and per-run hashes of the cell lists and per-step X, Z, heading, cursor and cumulative contacts. Plan offsets count completed updates. Witness steps start at one. Each roster lists original, adjacent and corridor in that order for the released controller, then the held-order pilot, then the optional early expiry controls.

## Repeat

Use Python 3.10+, Node and .NET 10 from repository root. The last command verifies the archived comparisons with Python alone.

```sh
python -B -X utf8 game/qa/leafpress_routes.py before .local-check/nightferry-live
python -B -X utf8 game/qa/leafpress_routes.py trial .local-check/nightferry-live
python -B -X utf8 game/qa/leafpress_routes.py after .local-check/leafpress-live
python -B -X utf8 game/qa/leafpress_routes.py seal .local-check/leafpress-nav/proof
python -B -X utf8 game/qa/leafpress_routes.py verify game/verification/arda-worlds/leafpress/routes
```
