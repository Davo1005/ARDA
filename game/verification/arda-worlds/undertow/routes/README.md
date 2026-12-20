# Salt Archive · Predicting the second turn

[Comparison](comparison.json) · [Photographs](../views/README.md) · [Native control](../checks/README.md) · [Driver](../../../../qa/undertow_routes.py)

Keep the **released entry and cooldown**. The tests exercise a restoration of the shelf order after an intervening request to return to spawn. They do not change player code. A1's earlier contact on the way to the shelf remains.

## Seeing the drift in time

At 60 Hz the held-order and adjacent-cell pilot receives the two orders at 1,300 and 1,350 ms. A plan becomes available after 102 updates. At the start of step 103 the feet are at (20.853098, 4.811029) m, moving at (−1.383895, −0.154859) m/s. The route to (24, 4.8) passes the usual walk test. A1 still carries speed from the trip back to spawn.

The [predictor](../../../../qa/undertow_forecast.cs) holds the requested velocity fixed for 100 ms. Both axes share the acceleration budget. Integrate the linear velocity ramp, then any remaining time at the requested speed. This forecasts feet at (20.864684, 4.798262). The sweep to these feet passes. The sweep from there to the planned point fails. In the original run A1 actually reaches Z 4.798423 at the end of step 108. The next sweep fails on 109 and the actor touches the shelf at 114.

The private test acts only on the first plan after a return order. It requires a grounded actor reversing into a combined first run, a clear current line and a clear approach to the projected feet. One variant releases input for that update. A second uses the normal low movement input of 0.15 towards the opposite side of the transverse drift, with both legs of a half-radius offset checked. Neither moves the actor directly or changes the cooldown. The [viewer](../index.html) shows the first variant.

| Held order and adjacent entry | First arrival in steps | Contact steps | Plans after this many updates |
|---|---:|---|---|
| [Before](before.json.gz) | 593 | 47, 114 | 0, 78, 102, 174 |
| [Release input once](after.json.gz) | 572 | 47 | 0, 78, 102 |
| [Counter drift once](side.json.gz) | 574 | 47 | 0, 78, 102 |

At 20 Hz, step 35 already starts 3.33 mm below Z 4.8. The bot aims at (20.8, 4.8375) on the short first segment. The projected exit is clear. All three trials finish in 141 steps. A check on Z alone would incorrectly flag this recovery. The [actual player controller](../regression/README.md#salt-archive) takes 136 steps at 20 Hz and 442 at 60 Hz on this order schedule. Promoting the test's western entry would still cost time.

## How far the result travels

Each variant replays the [Leafpress schedules](../../leafpress/routes/README.md) on Glasswing and Undertow. Both publications give the same results. Each set contains 640 schedules, 4,032 runs including deliberate deadline controls, and 21 legal footprint probes. Of these probes 15 clear the sweep. Reserved and avoided entries remain unavailable. The 48 runs in which the order expires before a return plan need no prediction. All 60 archived witness traces match. Across the original 4,032 runs, 16 differ from the historical Leafpress result. At 1,450 ms with a 1,200 ms gap, the later tangent correction already avoids one contact on both clocks without changing arrival. The table credits only differences from the current control.

| Experiment | Interventions | Earlier arrivals | Fewer contacts | Fewer plans | Later arrivals |
|---|---:|---:|---:|---:|---:|
| Release input | 228 | 224 | 144 | 132 | 0 |
| Counter drift | 228 | 228 | 228 | 172 | 0 |

The [wider check](wide.json.gz) keeps the original entry. It compares [each baseline update](../../../../qa/undertow_matrix.cs) against the actual compiled route. It includes eight fresh starts and 5,600 returns, four headings at 20 and 60 Hz, start times 1,100–2,300 ms and gaps 50–1,400 ms in 50 ms increments. All 2,295,996 baseline updates matched. These runs include the 640 original schedules.

Releasing input avoids 100 contacts and saves 100 plans. Countering drift avoids 104 and saves 104. No run takes longer. The four additional wins share a 60 Hz departure at 2,250 ms with a 550 ms gap. Step 169 is decisive. Releasing input brings contact forward from 178 to 176. Countering drift avoids it and brings arrival forward from 648 to 585. Test both sides of this case with uneven updates before considering any change to the released controller.

## Repeat

From the repository root, use Python 3.10+ and the .NET 10 SDK. The offline verification reads only the archive. A fresh comparison uses two Release publications and the steering source from this checkout. The wide control checks every recorded unmodified run against the corresponding compiled controller.

```powershell
$driver = 'game/qa/undertow_routes.py'
python -B -X utf8 $driver verify
python -B -X utf8 $driver trial .local-check/glasswing-live .local-check/undertow-previous
python -B -X utf8 $driver trial .local-check/undertow-live .local-check/undertow-current
python -B -X utf8 $driver seal .local-check/undertow-previous .local-check/undertow-current --out .local-check/undertow-repeat
python -B -X utf8 $driver verify --out .local-check/undertow-repeat
```
