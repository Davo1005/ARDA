# Salt Archive · The missed retry

[Results and all 35 slower visits](comparison.json) · [Paired records](visits.json.gz) · [Native A1 and A6 tracks](timeline.json) · [Test runner](../../../../qa/chalkline_salt.py) · [Native driver](../../../../qa/chalkline_salt.cs)

**Keep the lateral input private.** With a teammate moving through the aisles, the test bot avoided a wall contact in 660 visits but reached its shelf later in 35 of them. Those delays ranged from 50 to 1,600 ms. The original bot sometimes found a faster path on its next planning attempt.

| Paired schedules | Visits | Input applied | Earlier | Tied | Later | Wall contacts, original → pilot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Two consecutive uneven updates | 512 | 512 | 512 | 0 | 0 | 1,024 → 512 |
| Aisles in both directions | 1,860 | 10 | 10 | 1,850 | 0 | 92 → 82 |
| Moving teammate | 725 | 660 | 625 | 65 | 35 | 1,440 → 780 |

All 3,097 pairs finished. Each intervention removed one contact and one later planning attempt. None of the 930 inward visits triggered an intervention. Both directions were exercised, but only outbound A1 visits to the two far shelves showed a gain.

## A1 and A6 at 60 Hz

A1 starts at (18, 5), heads to (30.5, −2.85), turns home at 2,250 ms and receives the shelf order again at 2,800 ms. A6 starts at (29, 15) and sets off at 1,800 ms towards (20, −6).

* At step 169 A6 has 62 cells left. Both versions of A1 plan the same 43 cells with 14 changes of direction. They share cell 44171 at (26.8, 0) with A6. The private pilot issues one sideways movement input.
* The control contacts the wall at step 178. Its retry at 230 finds 44 cells with seven changes of direction and no shared cell. The pilot keeps its initial route. A6 follows the same recorded track in both runs.
* The control reaches the shelf at 9,100 ms, the pilot at 9,800 ms. Their closest sampled separations from A6 are 2.963 m at step 389 and 0.397 m at step 404 respectively.

Each slower pilot kept a 43-cell path with exactly one shared cell. The original bot took a 44-cell path with fewer bends on its retry. Ten of these retries still shared a cell. Cell count and reservation count alone cannot predict travel time here.

## Traffic and timing

The [room planner](../../../../work/full-game/PrismYard.Server/GameRoom.Bots.cs) collects the cells from each teammate's current cursor to the end of their route. The driver uses the same rule. A1 plans and steers first, then the ally. Both players spawn normally and use native movement. A reservation adds a planning cost. Another player does not physically stop the mover in this replay.

The ally is moving with reservations in 690 visits at step 169. The new route intersects those reservations in 195. The comparison uses simultaneous step ends from step 169 through the **earlier** A1 arrival in each pair. A close pass means the horizontal center distance fell below one player diameter of 0.90 m in at least one sample. This measures proximity on the flat floor and misses any crossings between updates.

| Close pass outcome | Visits |
| --- | ---: |
| Control only | 115 |
| Both | 28 |
| Pilot only | 100 |
| Neither | 482 |

The total drops from 143 to 128, yet 100 previously clear visits acquire a close pass. Of these, 95 already share a route cell at restoration. In the other five A2 receives its first order on the same update as the restoration, after A1 has planned. A1 sees no reservation. At 60 Hz this turns a 0.941 m minimum into 0.512 m. A future pilot should check simultaneous starts and both planning orders, then compare a traffic-aware retry with the current bot.

## Coverage and limits

* The [5,608 entry controls](../../undertow/routes/wide.json.gz) and [1,736 restored visits](../../fairlead/salt/clock.json.gz) reproduced exactly on the Fairlead publication. The summary records the server and map hashes plus the SHA-256 of each sorted, compact JSON control array.
* The [private forecast](../../../../qa/undertow_forecast.cs) can alter one movement input on the first eligible plan after restoring the order. The driver compares the instrumented control with the published bot at each update, including position, yaw, velocity, cursor, arrival, plan cells and wall sequence. It checks both actors' grounding and legal footprints. An arrival requires completion of the native route within 0.5 m of the requested coordinate, which may lie between mesh cells.
* The pair grid applies 16 × 16 update lengths from 1 to 100 ms at steps 169 and 170, with free aim and fixed west aim. Aisles cover slots 1, 2, 4 and 6 on both teams, eight targets excluding a bot's own start, and three reversal windows. For inward visits the bot walks to the far end first, then starts a new route with its actual position and velocity. In 630 cases the retry timer delays planning past the requested restoration.
* The five clocks used for aisles and traffic comprise 60 Hz and four uneven runs of four or eight consecutive updates starting at the restored request. Traffic includes five teammate routes starting at 100 ms intervals from 0 to 2,800 ms. Durations in the records use thirds of a millisecond. Plans and hits use one-based steps.
* These are scripted orders with eligibility checked every update. A live room uses a separate decision cadence, target selection and combat. The tests cover one ally at a time and use one planning order. The results describe these schedules only.

## A second test with disjoint routes

[The second replay](disjoint.json) withholds the correction unless A6 or the other assigned ally has already reserved at least one cell, with none on A1’s plan. This uses the information at the instant of the new plan, before either player moves. It also leaves A1 alone when both orders begin together. Only the private harness contains this rule.

The harness reran all 725 traffic pairs. The chosen plans were disjoint in 495 cases and the lateral input activated in 430. In all 430 the bot arrived earlier and saved a wall contact. The other 295 tied. Across the original comparison windows, 55 visits cleared the 90 cm threshold and no additional visit crossed it. For comparison with the first experiment, keep the same matched window when the pilot is withheld. Replaying both branches with the original input produces identical movements for the whole visit.

Two existing close passes still spent more updates below 90 cm. With A2 leaving at 2,100 ms the count rose from two to three. At 2,200 ms it rose from two to four. Compare actual elapsed time and closest approach with both planning orders before considering the rule for gameplay. Step counts alone do not establish duration on an uneven clock.

## Repeat

Python 3.10+ verifies the archive offline. A fresh capture also needs the matching publication, source checkout and .NET 10 SDK. The scratch folder receives full separation samples. The archive keeps the closest distance, its step, all steps below the threshold, and both bots' remaining cells at each A1 plan from restoration onward.

```powershell
$script = 'game/qa/chalkline_salt.py'
python -B -X utf8 $script verify
python -B -X utf8 $script capture .local-check/fairlead-live .local-check/chalkline-salt-repeat
python -B -X utf8 $script seal .local-check/chalkline-salt-repeat --out .local-check/chalkline-salt-repeat/review
python -B -X utf8 $script verify --out .local-check/chalkline-salt-repeat/review
```

The timeline contains `original` and `side` arrays. Each frame stores `[step, elapsedMs, A1x, A1z, A6x, A6z, A1plan, A6plan, A1arrived, A6arrived, A1wall, A6wall]`. Frame zero is the spawn. Subsequent frames use post-movement positions in meters, X right and Z down on the plan. The six flags record planning during the step, arrival state and new wall contact. Both tracks run natively through step 588.
