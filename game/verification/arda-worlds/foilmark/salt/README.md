# Salt Archive · A2’s next 100 ms

[Comparison](comparison.json) · [Plot data](plot.json.gz) · [Native records](orders.json.gz) · [Runner](../../../../qa/foilmark_salt.py) · [Private forecast](../../../../qa/foilmark_salt.cs)

**Keep this experiment private.** Predicting the next 100 ms prevented the seven longer close passes in each [Latchmark](../../latchmark/salt/README.md) control set. In the finer sweep it still allowed 166 closer passes per planning order. In the worst case the players passed 58 cm apart. The threshold for this study is 90 cm between centers on the flat floor, equal to two player radii.

## What the controller can know

A1 heads to (30.5, −2.85), turns home at 2,250 ms and resumes the shelf order at 2,800 ms. The earlier pilot proposes one lateral input when A1’s forecast indicates a wall risk and the ally has a reserved path with no cell on A1’s new route.

At that instant, the new test holds A1’s proposed input and the ally’s latest available input for a hypothetical 100 ms. It checks their starting separation and 400 more positions at 0.25 ms intervals. Each position comes from the published movement engine starting at the same current state. If any distance is below 90 cm the driver restores A1’s regular input before either player moves.

When A1 steers first, the forecast sees the other bot’s preceding input. When the ally steers first, the forecast sees its latest command. The decision receives no later orders, future update lengths or replay results. For a given departure and planning order the verifier requires an identical prediction across all five subsequent clocks.

## Original schedules

The published route and previous lateral pilot reproduced all 725 paired records in each order. The new test gates that pilot. Results below compare the gated visit with the published route under the same planning order.

| Result | A1 first | Ally first |
| --- | ---: | ---: |
| Lateral inputs proposed → applied | 430 → 420 | 450 → 440 |
| Earlier arrivals and wall contacts saved | 420 | 440 |
| Later arrivals | 0 | 0 |
| Visits below 90 cm after restoration | 143 → 88 | 148 → 88 |
| Longer close passes before → after the extra check | 7 → 0 | 7 → 0 |
| Remaining passes with a lower minimum distance | 7 | 7 |
| Shortest distance | 121.09 → 121.09 mm | 121.09 → 121.09 mm |
| Longest time below 90 cm after restoration | 600.645 → 391.772 ms | 600.645 → 391.772 ms |

Of the ten vetoes per order, seven avoided longer encounters. The other three also cost the pilot an earlier arrival and a shorter encounter. The largest drop in minimum separation occurred at a 2,300 ms departure with 100, 1, 100 and 1 ms updates. Separation fell from 729.94 to 608.99 mm.

Each set includes 25 simultaneous starts at 2,800 ms. A1 sees no reservation if it goes first, so no lateral input is proposed. With the ally first, the pilot proposes and retains 15. The number of close visits stays at five in the first order and falls from ten to five in the second.

## Exact A2 departures

A2 heads to (16, 5). The sweep tests every whole millisecond from 2,100 through 2,300 inclusive. Each departure uses 60 Hz and four uneven clocks from the earlier study. These 1,005 visits per planning order include 15 repeated controls at 2,100, 2,200 and 2,300 ms.

Off-grid commands split one regular update at the exact departure time. Both actors steer at the added boundary. Subsequent updates return to the original clock. Reversal and restoration remain at 2,250 and 2,800 ms. The extra update shifted A1’s restoration position by at most 0.000050 mm. Compare elapsed time across schedules because the step count can differ.

| Per order | Published | Previous pilot | With prediction |
| --- | ---: | ---: | ---: |
| Lateral inputs | 0 | 1,005 | 250 |
| Visits with longer exposure than published | — | 437 | 0 |
| Shortest distance | 702.04 mm | 580.76 mm | 580.76 mm |
| Longest exposure since restoration | 236.726 ms | 200.286 ms | 200.286 ms |
| Longest full exposure | 264.275 ms | 283.261 ms | 264.275 ms |

All 1,005 visits in each order still come within 90 cm. The test withholds all 755 proposed inputs through 2,250 ms. In each of those visits the earlier pilot would indeed come within 90 cm during the next 100 ms. Withholding avoided all 437 increases in duration. In the other 318 it gave up a shorter exposure that also brought the players closer.

All 250 proposals from 2,251 ms onward are accepted. Every one saves a wall contact, arrives earlier and spends less time below 90 cm. Of those, 166 come closer. In 48 cases the actual players already cross the threshold within the predicted 100 ms despite a prediction above 90 cm. These misses cover departures from 2,251 through 2,266 ms at 60 Hz or either eight-update burst. Inputs can change during this interval.

At **2,251 ms**, with the 100, 1, 100, 1 ms burst, the forecast ends at 902.09 mm. The encounter begins 101.386 ms after restoration, just beyond the forecast. The original and gated passes last 235.754 and 200.286 ms respectively, but minimum separation falls from 702.84 to 580.76 mm. In all 250 accepted visits the predicted minimum is at the horizon. A useful follow-up is to test a stricter decision when separation is still shrinking at that boundary.

## Measurement and limits

The replay uses [Latchmark’s native measurement method](../../latchmark/salt/README.md#estimating-time-between-updates). Independent copies of the pre-update motion state evaluate progressively longer portions of the same input. The measurement grid spacing is at most 0.0625 ms, with twenty bisections for sampled crossings. A short excursion wholly between samples could escape detection. An end-state check compares position, height, velocity and wall sequence with each actual movement.

Each gated visit runs separately. The driver requires it to match the chosen branch at every update for both actors, including feet, velocity, yaw, contact sequence and route cursor. It also checks the complete visit result before reusing that branch’s measurements. Both paired measurements stop at the earlier original or previous-pilot arrival. The verifier checks for any later near interval in the longer visit.

These scripted trials use one ally, per-update planning eligibility and no combat or external impulses. Proximity describes a shared area on the floor. The room planner penalizes reserved cells and does not enforce player separation. The results do not establish how often these situations occur in a live match.

## Reproduce

Python 3.10+ can verify the archive offline. New measurements require the matching publication, checkout and .NET 10 SDK.

```powershell
$script = 'game/qa/foilmark_salt.py'
python -B -X utf8 $script verify
python -B -X utf8 $script capture .local-check/latchmark-live .local-check/foilmark-salt-repeat
python -B -X utf8 $script seal .local-check/foilmark-salt-repeat --out .local-check/foilmark-salt-repeat/review
python -B -X utf8 $script verify --out .local-check/foilmark-salt-repeat/review
```

The full archive keeps fresh decisions, trajectory comparisons, result hashes and the fine sweep. It references the identical [Latchmark controls](../../latchmark/salt/orders.json.gz) by hash. The plot contains one row per departure, burst and order. `original`, `side` and `gated` denote the published route, previous pilot and new decision. `postMs` counts time below 90 cm since restoration and `totalMs` includes earlier exposure. `minimum` and `predicted` are in meters. `atMs` and `spans` use absolute milliseconds from spawn. `predictedAtMs` is relative to restoration.
