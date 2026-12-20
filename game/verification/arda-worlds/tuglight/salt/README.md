# Salt Archive · A2’s turn after the forecast

[Results](comparison.json) · [2,500 ms tracks](focus.json) · [2,533 ms counterexample](residual.json) · [Plot data](plot.json.gz) · [Native records](orders.json.gz) · [Timing](timing.json.gz) · [Runner](../../../../qa/tuglight_salt.py) · [Turn recorder](../../../../qa/tuglight_salt.cs)

**Keep the veto private.** It still brings the players closer in 34 of 1,005 visits per planning order. All 34 use A2 departures from 2,517 through 2,533 ms with either the 100, 1, 100, 1 ms burst or the 54, 2, 43, 5, 99, 36, 71, 3 ms burst. The previous 725 controls and 1,005 earlier departures per order had missed this range.

## New departure sweep

A2 leaves for (16, 5) at every whole millisecond from 2,400 through 2,600. Each departure uses 60 Hz and four uneven clocks. A1 resumes its shelf order at 2,800 ms. The [Goldtrace rules](../../goldtrace/salt/README.md) test whether the first 100 ms of held input reach their minimum at the end of the forecast below 1.10 m. At that boundary, one alternative evaluates another 50 ms. The other withholds the lateral input immediately.

| Rule | Earlier arrivals | A1 wall contacts | Closer passes | Minimum distance | Time below 90 cm, all visits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published | — | 2,010 | — | 703.83 mm | 213.730 s |
| 100 ms | 1,005 | 1,005 | 268 | 602.19 mm | 119.453 s |
| Extend, A1 first | 585 | 1,425 | 100 | 639.79 mm | 152.831 s |
| Extend, A2 first | 670 | 1,340 | 134 | 638.27 mm | 146.521 s |
| Veto | 420 | 1,590 | 34 | 669.04 mm | 165.937 s |

Each row covers one planning order. Shared rows have the same results in both. A closer pass means the minimum fell below 90 cm and was smaller than in that published visit. The published pair came within 90 cm in all 1,005 visits. Each alternative reduced that count to 922. None prolonged exposure or delayed arrival. All 34 remaining veto cases began after 150 ms. Both extension and veto avoided every missed pass inside the first 150 ms.

## What happens at 2,500 ms

At the restoration, holding A2’s available command predicts a 905.92 mm gap at +150 ms with A1 first and 918.59 mm with A2 first. A2 can steer again during that time. The next table shows the actual movement when the lateral input is issued. The two orders produce identical measured positions in these examples.

| Updates in ms | Actual gap at +150 ms | Close interval after restoration | A2 steers into next leg | Minimum, published → lateral |
| --- | ---: | ---: | ---: | ---: |
| 100, 1, 100, 1 | 938.3 mm | 166.101–344.726 ms | +201 ms | 730.13 → 639.79 mm |
| 54, 2, 43, 5, 99, 36, 71, 3 | 992.4 mm | 187.372–326.916 ms | +203 ms | 747.43 → 731.55 mm |

The pair is already close by the time A2 changes its target direction. A2 carries its velocity through the turn. Its actual movement direction first differs by at least 45° from its initial velocity at +318.667 and +329.667 ms respectively, sampled at update boundaries. Veto keeps the published path on both visits.

## Why veto still misses 34

At **2,533 ms** with the 100, 1, 100, 1 ms burst, A1 first sees the preceding A2 command. A2 then issues a different direction on the same update. Letting A2 plan first exposes the fresh direction. The 100 ms forecast minimum changes from 1.256 to 1.137 m. Both clear 1.10 m, so neither rule intervenes. Independently holding those inputs to +150 ms gives 1.197 and 0.976 m. Actual separation then is 0.996 m.

The pair crosses 90 cm at +183.509 ms, A2 advances to its next route target at +218.667 ms, and minimum clearance occurs at +285.272 ms. Exposure falls from 208.636 to 166.541 ms, while minimum distance falls from 748.59 to 669.04 mm. A1 saves a wall contact and arrives 1,033.3 ms earlier. Swapping the order alone cannot protect this pass. A useful next test is to recheck relative motion after both commands are available, before committing A1’s input, around the 2,517 and 2,533 ms boundaries.

## Checks and cost

The private drivers reran the full 725 traffic pairs, including 25 simultaneous starts, and 1,005 earlier visits from 2,100 through 2,300 ms per order. Their complete records matched [Foilmark](../../foilmark/salt/orders.json.gz) and [Goldtrace](../../goldtrace/salt/decisions.json.gz), including prior forecasts and both decision branches. The new sweep overlaps the older controls at 2,400, 2,500 and 2,600 ms. Keep these suites separate when counting visits.

The timing run evaluated the same regular-clock states in all six rule orderings, pinned to one logical processor after warmup. It recorded 17,640 predictor calls across all suites. In the new sweep when the extension condition held, the median and p95 were 509.0 and 667.3 µs for extension, and 338.2 and 491.0 µs for veto. Their median allocations were 150 and 100 KiB. These timings include private copies of the movement state and exclude rendering and path planning.

This is scripted movement with one teammate, no combat and no pushes. Exposure uses [native partial updates](../../latchmark/salt/README.md#estimating-time-between-updates) on a grid of at most 0.0625 ms, with sampled threshold crossings refined by bisection. Shorter excursions can escape detection. A near pass measures horizontal centers within one player diameter on the floor. It does not imply a collision response.

## Data and reproduction

The plot follows Goldtrace’s schema. `held100` and `held150` always evaluate both forecast endpoints, even when the live decision in the experiment would stop after 100 ms. `actual100` and `actual150` measure the same times with subsequent steering on the proposed lateral path. These diagnostic samples never influence a choice.

In the focus and residual files, `actual` and `held` rows contain `[ms, A1x, A1z, A2x, A2z]` with time relative to restoration. The movement records contain the update start and duration in thirds of a millisecond, then both positions, both velocities, both requested velocity vectors and both route cursors. Each vector uses X then Z. The compact records retain A2’s timing, velocity, requested vector and cursor. `commandTurnMs` compares A2’s requested movement with the input used in the forecast. `velocityTurnMs` compares native velocity with its direction at restoration. Both use the first update boundary at least 45° away. `nextCellMs` marks the first cursor change.

Python 3.10+ verifies the stored observations. For fresh measurements use the matching publication, source checkout and .NET 10 SDK. Keep other heavy jobs idle during timing.

```powershell
$script = 'game/qa/tuglight_salt.py'
$work = '.local-check/tuglight-salt-repeat'
python -B -X utf8 $script verify
python -B -X utf8 $script capture .local-check/goldtrace-live $work
python -B -X utf8 $script timing .local-check/goldtrace-live $work
python -B -X utf8 $script seal $work --out "$work/review"
python -B -X utf8 $script verify --out "$work/review"
```
