# Rimshift · changing course beside the east deck

**All 96 original replacement requests reached the new goal.** In the [paired results](results.json), 16 requests previously exhausted four retries. Each is one of eight stressed starts repeated with the same route object and a fresh one. All 272 previously successful runs in the 288-case matrix were unchanged, including the movement hashes. No controlled departure registered a wall contact.

## Follow the turn

[Wheeltrack](before-trace.json.gz) and [Rimshift](after-trace.json.gz) contain the 60 Hz east-lane run starting 74 mm off the grid with an outward impulse. The trace records actual feet after each step, yaw, cursor, plan length and contact count. Any samples after the end of the simulation carry `isReplayHold: true` and only keep the comparison on screen.

The target changes from (17.475, −8) to (17.6, −6.8) at tick 30. The bot's feet are then at (17.28938, −11.60019). Its lateral offset exceeds the 75 mm acceptance radius and the deck blocks a direct inward step. Wheeltrack brakes to a stop near z −11.30 and exhausts the last attempt at tick 126. Rimshift continues alongside the deck to a legal handover, turns and reaches the new cell at tick 145. Its final position is (17.60224, −6.85722), about 57.27 mm from the requested mark.

The [original tests before](before-extra.json.gz) and [after](after-extra.json.gz) repeat six offsets, two impulses, 20 and 60 updates per second and two axes. One axis uses the actual layout. The other transposes the whole fixture, including the raised deck and buildings. The cases cover a slower crouched traverse, outward and backward device movement, two turns, a replacement goal and the fresh-route control. We check the last cell and physical distance from the requested point independently of the arrival flag. The worst replacement error was 60.49 mm.

## New stress tests

[Before](before-stress.json.gz) and [after](after-stress.json.gz) cover 18 conditions at both rates on both axes at +63 and +74 mm. The tests ask the game's planner only when `NeedsPlan` allows it. New goals become eligible after half a second. Each control permits at most five calls, at least 400 ms apart. Each step must stay grounded, remain in an occupiable position, respect the facing override and keep speed within 6 m/s.

| Scenarios | Cases | Wheeltrack | Rimshift |
| --- | ---: | --- | --- |
| Forward, reverse, moving, pivot and southbound | 40 | No route | All reached latest point |
| Reservation behind bot, release at either end, initial cell occupied | 32 | No route | All reached latest point |
| Reservations along the passage or at the turn | 56 | No route | All withheld |
| Goal in a pillar or before the first safe turn | 16 | No route | All withheld |

The 72 valid cases finished within 65.21 mm of their latest requests. A moving target changed twice along the route. A pivot switched ends while the bot was moving. The independent southbound start reached z −15.2 before changing goal to (17.2, −20). The reverse request on the longer side started near z −11.6 and finished at (17.2, −18).

Reservations model the future cells of teammates, as in the room planner. They do not place additional solid actors. Occupying the initial grid cell rejects the first request. The bot coasts 30 cm as it brakes, leaving that reservation behind. The next attempt succeeds using free cells. Holding cells farther down the passage or at either turn yields no shortcut. The deliberate short target at (17.2, −10.8) leaves too little room to turn. The pillar at (19, −2) is not an occupiable target. These controls show bounded refusal during the measured interval. They do not claim eventual recovery with a permanent obstruction.

## Existing movement and cover

The 7,152 ordinary departures matched the [Wheeltrack ledger](../../wheeltrack/routes/after-facing.json.gz) in full. The [16 team starts before](before-seats.json.gz) and [after](after-seats.json.gz) match across both approaches and exits. The [control receipts](controls.json) also match all eleven previous Coalclay ledgers after changing only the publication stamps, including the blocked diagonal, 192 offsets, 14 pings, five rooms, 84 rack goals, 132 van shots and 21,600 geometric segments.

## Timing on ordinary legs

Four fresh processes used logical processor 4 with tiered compilation disabled. Each discarded four passes, then timed eleven batches of all 16 seats. The table gives median elapsed nanoseconds per steering call. The two builds reproduced the same steps and touch counts in every batch.

| Leg | Wheeltrack 1 | Rimshift 1 | Rimshift 2 | Wheeltrack 2 |
| --- | ---: | ---: | ---: | ---: |
| Approach | 63.2 | 63.9 | 65.3 | 63.8 |
| East exit | 199.5 | 200.8 | 199.8 | 199.3 |
| Open aisle outward | 63.8 | 65.1 | 65.8 | 64.6 |
| Open aisle back | 62.1 | 62.3 | 64.3 | 63.3 |

This comparison covers steady steering on existing routes. It excludes path searches, including the new fallback, as well as movement integration, rendering and network work.

## Repeat

Run from the repository root with published games in the two directories below. The probe extends the original Wheeltrack fixture in a private build folder without editing it. Timing needs Python's psutil and a quiet interval. Select an available logical processor instead of 4 if needed. The final command verifies the archive offline.

```powershell
$before = '.local-check/wheeltrack-run'
$after = '.local-check/rimshift-run'
python -B game/qa/rimshift_nav.py before $before
python -B game/qa/rimshift_nav.py after $after
python -B game/qa/rimshift_nav.py pinned $before $after 4
python -B game/qa/rimshift_nav.py seal .local-check/rimshift-nav/sealed
python -B game/qa/rimshift_nav.py verify game/verification/arda-worlds/rimshift/routes
```
