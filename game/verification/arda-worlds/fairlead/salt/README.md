# Salt Archive · A1 on uneven updates

[Interactive clock](../index.html) · [Measurements](comparison.json) · [Native record](clock.json.gz) · [Test runner](../../../../qa/fairlead_salt.py) · [Replay](../../../../qa/fairlead_salt.cs)

Keep this experiment outside the player. A1 receives the spawn order at 2,250 ms, then turns back to shelf 19 at 2,800 ms. Only the **movement input at step 169** changes. The released entry cell, requested angle at the turn, retry deadlines and planner stay intact. Every visit keeps the earlier contact at step 47.

## Try a different duration

Open the [viewer](../index.html), choose the second tab and set step 169 to 35 ms. Both the original approach and a single braking update touch the shelf again. At 36 ms the braking update prevents the second contact. The lateral input prevents it in both cases. A faster arrival alone is an unreliable indicator of whether a collision was avoided.

The 60 Hz reference has 648 steps and two contacts. The earlier braking trial moves the second contact from 178 to 176, with no arrival gain. Countering drift once reduces the trip to 585 steps, with no second contact. These are the three approaches from [Undertow](../../undertow/routes/README.md) at the released entry.

| Response at restoration | Second contacts avoided | Earlier arrivals | Later arrivals | Plans saved |
|---|---:|---:|---:|---:|
| Release input for one update | 260 | 400 | 0 | 400 |
| Counter transverse drift once | 1,736 | 1,736 | 0 | 1,736 |

The lateral input saved 1.033 to 1.067 seconds in this family. Releasing input also produced 140 earlier arrivals with the second contact still present. The 1,736 visits are four headings on the same 434 schedules. The [viewer table](clock.js) shares the identical timing and event results across headings.

## What the driver checks

The [forecast](../../../../qa/undertow_forecast.cs) tests the sweep to the projected feet, then the sweep from there to the destination. Both movement axes share one acceleration budget. The short counter-input requires a clear transverse move and a clear exit. No part of this test overrides collision or assigns the player a position.

A normal update lasts 50 thirds of a millisecond. One schedule keeps the 60 Hz clock. For step 168, the test tries 1–33 ms and compensates at step 167, keeping the pair at exactly 100 thirds. For each step from 169 to 172, the test varies just that step between 1 and 100 ms. Step numbers start at one. Each plan offset counts already completed steps. The driver verifies the restored order time, cell lists, and initial aim against the compiled bot. Movement matched on 1,122,464 control updates per publication.

The separate [original 5,608 visits](../../undertow/routes/wide.json.gz), including fresh orders and two update rates, reproduce exactly on both server builds. The new tests concentrate on one restored approach to one shelf. A more general pilot should include the opposite direction, other aisles, redirected paths with moving blockers, and consecutive irregular updates before changing steering in the game.

## Repeat

The offline check uses Python 3.10+. For new captures use the same checkout and the .NET 10 SDK. Keep separate scratch folders for each publication.

```powershell
$script = 'game/qa/fairlead_salt.py'
python -B -X utf8 $script verify
python -B -X utf8 $script capture .local-check/undertow-live .local-check/fairlead-a1-before
python -B -X utf8 $script capture .local-check/fairlead-live .local-check/fairlead-a1-after
python -B -X utf8 $script seal .local-check/fairlead-a1-before .local-check/fairlead-a1-after --out .local-check/fairlead-a1-repeat
python -B -X utf8 $script verify --out .local-check/fairlead-a1-repeat
```
