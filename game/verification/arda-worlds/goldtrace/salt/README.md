# Salt Archive · One extra 50 ms

[Comparison](comparison.json) · [Five clocks at 2,500 ms](edge.json) · [Departure sweep](plot.json.gz) · [Decisions](decisions.json.gz) · [Timing](timing.json.gz) · [Native test](../../../../qa/goldtrace_salt.cs) · [Runner](../../../../qa/goldtrace_salt.py)

**Keep both rules private.** Extending the forecast to 150 ms prevented every missed close pass through that horizon in the test. Simply withholding the same proposals also did so. The extension recovered five earlier arrivals per order. In two of those five, A1 and A2 passed closer together after the forecast ended.

## Decision

A1 resumes its shelf order at 2,800 ms. The [earlier trial](../../foilmark/salt/README.md) proposes a single sideways movement input when a wall risk is present and the ally has a known route with no shared cells. The predictor holds A1’s proposed input and the most recent ally input available when A1 steers. It receives no future command or update duration.

The first 100 ms use 400 paired samples at 0.25 ms intervals plus the starting distance. All three rules reject the input if the forecast dips below 0.90 m. When the first minimum occurs at the final sample and is below 1.10 m, two alternatives are tested.

* **Extend** evaluates the same held inputs through 150 ms with 200 more paired samples and applies the same 0.90 m test. There is no second extension.
* **Veto** withholds the lateral input immediately.

The prediction evaluates each elapsed time independently from the same initial state using the published movement integrator. Only the selected input reaches the actual movement step. The test does not lengthen a game update to 150 ms.

## Traffic controls

Each order contains the same 725 schedules. A1 first sees its ally’s previous command. Ally first lets A1 see the latest command. Compare each test with the published route in its own order.

| Order and rule | Earlier arrivals | A1 wall contacts | Visits below 90 cm | Closer than published while below 90 cm | Missed by 150 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| A1 first, published | — | 1,440 | 143 | — | — |
| A1 first, 100 ms | 420 | 1,020 | 88 | 7 | 6 |
| A1 first, extend | 410 | 1,030 | 88 | 2 | 0 |
| A1 first, veto | 405 | 1,035 | 88 | 0 | 0 |
| Ally first, published | — | 1,445 | 148 | — | — |
| Ally first, 100 ms | 440 | 1,005 | 88 | 7 | 6 |
| Ally first, extend | 430 | 1,015 | 88 | 2 | 0 |
| Ally first, veto | 425 | 1,020 | 88 | 0 | 0 |

A miss is an accepted lateral input whose measured path comes within 90 cm during the stated interval after restoration. The common 150 ms window includes 50 ms beyond the older rule’s forecast. That rule missed zero in the first 100 ms of these controls. Among withheld proposals, four would stay clear through 150 ms with extension and nine with veto, per order.

Neither alternative introduced a close visit, prolonged time below 90 cm or delayed arrival against the published route. Across each control set the shortest separation remained 121.09 mm. The longest post-restoration exposure fell from 600.645 to 391.772 ms. On the 25 simultaneous starts in each set, none met the extension condition. Both alternatives kept zero lateral inputs when A1 planned first and 15 when the ally planned first.

## Where the rules disagree

Only A2’s 2,500 ms departure towards (16, 5) separates these rules. The projected minimum at 150 ms was 905.92 mm with A1 first and 918.59 mm with A2 first. The actual outcomes below match across orders. Veto follows the published route here.

| Uneven updates after restoration, ms | Minimum, veto → extend | Time below 90 cm, veto → extend | Arrival gain |
| --- | ---: | ---: | ---: |
| 60 Hz | 771.83 → 819.86 mm | 190.311 → 106.922 ms | 1,050.0 ms |
| 1, 100, 1, 100 | 730.46 → 777.64 mm | 224.793 → 122.179 ms | 1,050.0 ms |
| 100, 1, 100, 1 | 730.13 → 639.79 mm | 224.490 → 178.625 ms | 1,033.3 ms |
| 3, 71, 36, 99, 5, 43, 2, 54 | 753.00 → 804.29 mm | 201.284 → 106.467 ms | 1,066.7 ms |
| 54, 2, 43, 5, 99, 36, 71, 3 | 747.43 → 731.55 mm | 201.296 → 139.544 ms | 1,066.7 ms |

The two closer encounters start about 166 and 187 ms after restoration. The next useful test is a fine departure sweep around 2,500 ms with the two burst orders reversed. Check how often the distance is still falling at the 150 ms boundary and whether the approach remains close after A2 receives its next command.

## Fine departures

For A2 departures at every whole millisecond from 2,100 through 2,300, each order includes five clocks per departure. The 1,005 visits overlap the controls in 15 cases. Exact off-grid starts split one update and retain the original reversal and restoration times.

The 100 ms pilot accepted 250 inputs, missed 48 passes within 100 ms and missed all 250 within 150 ms. The extension and veto both returned to published movement in every visit. This prevented the 166 closer passes but gave up all 250 earlier arrivals and wall contacts saved. Every visit still crossed the threshold. Minimum separation returned from 580.76 to 702.04 mm and the longest time below 90 cm after restoration rose from 200.286 to 236.726 ms. The published route and both alternatives each recorded 2,010 contacts per order.

## Prediction cost

The timed process pinned itself to one logical processor and disabled tiered compilation. It warmed the predictors, then ran all six orderings of the three methods on the same inputs. The measurements cover 10,404 calls from 578 proposals across both planning orders. Each schedule family uses the regular clock once, since the five later clocks give identical predictions. The control and fine suites retain their repeated cases.

| When the first minimum is at 100 ms below 1.10 m | Median | p95 | Median allocation |
| --- | ---: | ---: | ---: |
| 100 ms | 339.9 µs | 460.1 µs | 100 KiB |
| Extend | 509.5 µs | 666.1 µs | 150 KiB |
| Veto | 340.1 µs | 455.1 µs | 100 KiB |

The other proposals took 337.3–337.6 µs at the median. These are local wall times for the prediction code including private state copies. They exclude the route planner, game loop and rendering. No predictor is deployed.

The literal extension condition fired in 20 controls and 835 fine visits per order. In five controls and 585 fine visits, the first 100 ms had already ruled out the lateral input. Skipping the extension in those cases would save 1,000 and 117,000 paired samples respectively without changing a decision.

## Evidence and limits

The replay used the Foilmark publication. Its artwork revision differs from the earlier archive. The verifier checks every rerun control and fine record against [Foilmark’s measured branches](../../foilmark/salt/orders.json.gz), including routes, forecasts, movement samples and decisions. The extension and veto also run natively. At each update both players’ feet, velocity, yaw, contact sequence and route cursor must match the selected branch. The result hash must match the full visit. The archive stores those checks and reuses matching movement records.

Exposure starts at restoration and ends at the earlier matched arrival. The [native measurement grid](../../latchmark/salt/README.md#estimating-time-between-updates) uses intervals no longer than 0.0625 ms and refines sampled threshold crossings. It may miss a crossing wholly between samples. This is a scripted two-player study with no combat, pushes or live target selection. A 90 cm center distance measures proximity on the same floor.

The plot and edge data use meters and milliseconds. `original`, `side`, `gated`, `extended` and `veto` identify published movement, the earlier disjoint-route pilot, its 100 ms filter and the two new alternatives. `predicted150` is the minimum through the actual forecast horizon, which stays at 100 ms when `terminal` is false. A missing forecast means the earlier pilot proposed no input. Prediction times are relative to restoration. Measured `atMs` and `spans` are absolute times from spawn.

## Repeat

Python 3.10+ verifies the archive offline. Captures need a matching checkout and publication with the .NET 10 SDK. Run timing with other heavy jobs idle. The timings will vary by machine.

```powershell
$script = 'game/qa/goldtrace_salt.py'
$work = '.local-check/goldtrace-salt-repeat'
python -B -X utf8 $script verify
python -B -X utf8 $script capture .local-check/foilmark-live $work
python -B -X utf8 $script timing .local-check/foilmark-live $work
python -B -X utf8 $script seal $work --out "$work/review"
python -B -X utf8 $script verify --out "$work/review"
```
