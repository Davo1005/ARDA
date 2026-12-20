# Nightferry · Salt Archive

## A1 at shelf 19

**Keep the experimental turn out of live play.** Returning to spawn after the [held-order experiment](../../wickflash/routes/README.md) can start the bot on a different grid cell. Saved velocity also affects the next turn. Matching the clock of the three planning decisions alone does not preserve the route.

A1 starts at (18, 5), heads for (30.5, −2.85), reverses to spawn and then takes the original order again. The table gives arrival steps at 60 Hz looking east. Each row starts with released steering and transfers only the named state from the experimental run immediately before the first reversal. X runs along the original approach and Z across it.

| Departure state transferred | Orders at 1,300 then 1,350 ms | Orders at 1,250 then 1,850 ms |
| --- | ---: | ---: |
| None | 442 | 537 |
| Feet | 573 | 698 |
| Lateral velocity Z | 498 | 493 |
| Forward velocity X | 439 | 536 |
| Both velocities | 496 | 715 |
| Feet and X velocity | 576 | 699 |
| Feet and both velocities | 576 | 699 |

In the first example the trial moved the feet 65.86 mm east and 65.36 mm north at departure. Planning still occurred at offsets 0, 78 and 102. The replacement plans contain 8 then 45 cells in the release and 9 then 46 in the trial. The first return anchor changes from 47720 to 47721. Transferring the feet back into the trial gives 496 steps. Returning the velocities as well restores 442.

The [anchor probes](comparison.json) hold X at the western tangent, 21.175. The sweep to grid X 21.2 fails at Z 4.799999 and succeeds at 4.800001. Both feet positions are legal. The planner chooses X 20.8 in the first case and X 21.2 in the second. Combining either experimental X with the original Z would place A1 inside the blocked strip. The crossover therefore moves both feet coordinates together. The contact latch follows the feet, with a separate control preserving the host's latch.

In the second example a feet-only transfer adds a fourth plan at offset 212. Both velocity components alone add one at 229. The complete transfer reproduces the pilot's extra plan at 213. These are controlled exchanges in the QA process. They do not change the player, planner or speed rules in either publication.

### All late orders

[The replay](exits.json.gz) holds 640 schedules at 20 and 60 Hz, four headings, ten reversal times and eight gaps. All 1,280 original histories reproduce Wickflash's plans, contacts, adjustments, final feet and arrival steps. Nine states per side give 11,520 runs. The two histories in each pair exchange state in both directions while retaining their own route controller and target sequence. The motion field names are the internal velocity components before the equipment speed multiplier.

* When both controllers can immediately plan, transferring the complete departure state reproduces the donor's arrival tick, final feet, state at the second request, subsequent planning offsets and contacts in 576 of 576 cases each way. This comparison does not require identical intermediate frames.
* In the other 64 cases the first reversal is at 1,900 ms. Released steering has just replanned at offset 36 or 107. Its 400 ms cooldown can prevent that request from becoming a plan before the next order. The test expires only this one deadline in 128 additional runs. Timing alone changes 60 of 64 arrivals. Expiry plus the full transfer reproduces all 64 donor outcomes.
* In each roster adjacent entries are released then experimental. Masks 0–8 mean untouched, feet, Z velocity, feet plus Z velocity, X velocity, feet plus X velocity, both velocities, full transfer, and feet retaining the original contact latch. Plans count completed updates from zero. Contact numbers identify the step just taken. The 72 detailed witnesses include full cell lists and selected movement frames.

## Published builds

Wickflash and Nightferry replay both teams standing and crouched on the actual server assemblies. The result compares ten native data sets to [Threadwell](../../threadwell/routes/README.md), stripping only publication identifiers. The shared route hashes cover 128 moving and held pairs, six single-step windows, four player circuits and two 49-leg bot patrols. The separate shelf tests cover 80 walking legs, 48 reciprocal and boundary rays and 256 bot legs from all 16 seats. The released A1 still touches shelf 19 at step 47 and replans at 121.

The test includes 944 opening shots, 204 roster controls, 1,388 additional timing checks and 1,680 near-recipient shots per publication. These check server movement and damage. They make no claim about the rendered appearance of the lamps.

## Repeat

Run from the repository root with Python 3.10+, .NET 10 and both published directories. The exchange harness builds a separate copy of the earlier trial controller against Wickflash. It reads and writes isolated player objects only in its process. The last command verifies the archived ledgers offline with Python.

```sh
python -B -X utf8 game/qa/nightferry_routes.py before .local-check/wickflash-live
python -B -X utf8 game/qa/nightferry_routes.py trial .local-check/wickflash-live
python -B -X utf8 game/qa/nightferry_routes.py after .local-check/nightferry-live
python -B -X utf8 game/qa/nightferry_routes.py seal .local-check/nightferry-nav/proof
python -B -X utf8 game/qa/nightferry_routes.py verify game/verification/arda-worlds/nightferry/routes
```
