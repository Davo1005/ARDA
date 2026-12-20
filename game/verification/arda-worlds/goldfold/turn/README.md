# Glaze Circuit · paper hall return

**Keep live steering unchanged.** In Inkferry and Goldfold, all 16 trials with the shipped steering policy reached their assigned goals on the first plan, without contact. That includes the runs handed off after a crouched walk. A synthetic crouch override needed five plans outbound and three back.

## What touches the jamb

From inside the studio the path heads north, then east along the outside of the doorway. The player centre must clear the expanded corner at x −15.05, z 11.6. Both teams gave these results. Ticks start at 1 on each leg.

| Control | Rate | First touch out / back | Contact events out / back | Arrival tick out / back |
| --- | --- | --- | --- | --- |
| Scripted standing | 60 | 257 / none | 1 / 0 | 3412 / 3370 |
| Scripted crouched | 60 | 508 / none | 1 / 0 | 7034 / 6680 |
| Shipped steering, either starting posture | 60 | none / none | 0 / 0 | 573 / 457 |
| Shipped steering, either starting posture | 20 | none / none | 0 / 0 | 170 / 138 |
| Synthetic forced crouch | 60 | 71 / 716 | 4 / 2 | 1247 / 1106 |
| Synthetic forced crouch | 20 | 24 / 236 | 4 / 2 | 411 / 361 |

The scripted walker targets each cell to 2 mm. It first reaches the west face at z 11.599997269 standing and 11.599994997 crouched. Standing motion escapes without a replan. While crouching, the walker makes 30 consecutive steps of less than 0.1 micrometres. At z 11.599999630 the next waypoint is still 25 cm away. The first six replacement points are (−15.2, 11.6), (−15.2, 12), (−14.8, 12), (−14.4, 12), (−14, 12), (−13.6, 12).

The archived control first moves north from the stalled position, then east, leaving 5.985 mm clear. A second isolated test asks for the same 6 mm offset **before** turning east. The diagonal fails the segment check, while both parts of the split move pass. Neither team touches the wall. Standing takes 3,381 ticks and crouching takes 6,702. Minimum sampled gaps are 5.176 and 4.901 mm.

## Scope and reproduction

Two observation hooks in scratch copies of the QA drivers record the approach inputs and the per-step corner motion. Each replay begins at spawn and repeats that input sequence at 60 Hz. The harness checks exact feet, yaw, contact counter and stance at handoff. Return trips start where each outbound trip ends. It runs the published `BotRoute.Plan`, `Steer` and `Player.Move` on fixed goals with no opponents or traffic. The timer checks for new plans every 400 ms. This isolates the route controller from match decisions.

The normal `SetInput` resets crouch. Only the synthetic `forced` rows reapply crouch after steering, preserving the issued forward, strafe and yaw values. The `split` trial is a QA alternative only. The two releases have identical raw traces. `corner.json.gz` stores near-jamb poses and touch samples per trial. `contacts` counts increments of the actual wall-contact counter, while `contactTicks` counts sampled wall overlap including tangency within 1 nanometre. The interval between controller decisions can include several such samples.

The [Kilnmark ledgers](../../kilnmark/routes/README.md) supply the unchanged 416 assigned legs, 36 patrol turns, original six-node retry and post-contact control. Run from the repository root with Node, .NET 10 and Python with Playwright installed. No browser is launched here.

```sh
python -B game/qa/goldfold_turn.py before .local-check/inkferry-live
python -B game/qa/goldfold_turn.py after .local-check/goldfold-run
python -B game/qa/goldfold_turn.py seal .local-check/goldfold-nav/turn-proof
python -B game/qa/goldfold_turn.py verify game/verification/arda-worlds/goldfold/turn
```
