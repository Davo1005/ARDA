# Wheeltrack · first turn off the east deck

**All 16 real departures reached the exit without a wall contact.** Ferrule touched the wall on 15 of them. Both builds first walked from every team seat to the same east stop. They used the same approach cells, starting positions and movement rules. The initial trip to the stop still registered 15 contacts across the roster. This fix concerns the departure.

[Before](before-seats.json.gz) and [after](after-seats.json.gz) include each ground position, cursor and yaw at 60 updates per second. Tick zero is the first move after the exit plan. Cyan reached the exit on tick 95 instead of 108. Amber seats 1–7 reached it on tick 94 instead of 105. Amber seat 8 stayed at 94.

## Stress tests

The [report](results.json) checks four view directions, 149 starts at one-millimetre intervals, three starting impulses, 20 and 60 Hz, and both axes. The second axis transposes the deck and all obstacles for a synthetic control. The 5 ms impulse precedes planning. Contact counts exclude that pulse. Travel-facing, fixed diagonal, rearward and swinging yaw each produced the same counts.

| Per view direction | Ferrule | Wheeltrack |
| --- | ---: | ---: |
| Reached on the first plan | 1,786 / 1,788 | 1,788 / 1,788 |
| Wall contacts on departure | 658 | 0 |
| Changed planned cells | — | 0 |

In each orientation two previously failed runs reached their goal, 890 finished earlier and 896 on the same tick. Turns and arrivals were 24 and 29 at 20 Hz, 78 and 95 at 60 Hz. No step left the floor or crossed an invalid position. [All 7,152 results](after-facing.json.gz) match the uncached [Ferrule experiment](../../ferrule/routes/east/results.json). The shared baseline file [original-facing.json.gz](../../ferrule/routes/east/original-facing.json.gz) matches the live Ferrule rerun. The traces in those files cover +74 mm starts with outward movement and natural steering. The remainder have cell lists and summaries.

The separate Coalclay regression compared eleven full ledgers per assembly against the retained Imprint and Clasp runs. Only publication stamps are substituted. Both sets matched, including the blocked diagonal, 192 offsets, 14 ping cases, 84 rack goals, five rooms, 132 van shots and 21,600 geometric segments. [Controls](controls.json) include the hashes.

## What happens if the goal changes mid-route?

The [extra driver](../../../../qa/wheeltrack_nav.cs) adds 288 paired runs. Six offsets combine with two rates, two axes and two impulse states. Four runs per condition test crouching, a 35 mm outward displacement, a 20 cm backward displacement and a second turn. Crouching replays the exact steering input through the player's slower stance. Displacements use the device sweep. All 192 now finish with no contacts.

The remaining two runs per condition request a new goal after half a second, once on the current route and once on a fresh one. The new goal moves from (17.475, −8) to (17.6, −6.8), meeting the game's normal replanning threshold. The probe permits four retries at 400 ms intervals. Responses matched on reused and fresh objects, including the recorded motion hashes.

| Perturbations | Ferrule | Wheeltrack |
| --- | ---: | ---: |
| Four movement controls | 184 / 192 | 192 / 192 |
| Retarget on current route | 18 / 48 | 40 / 48 |
| Retarget on a fresh route | 18 / 48 | 40 / 48 |
| Total | 220 / 288 | 272 / 288 |

**Eight starts still lack a new plan on both route objects.** All also failed before. At +63 and +74 mm with an outward impulse, feet have drifted to x 17.27838 or 17.28938 at z −11.60019 on the original axis. The nearest point on the old route is (17.2, −11.6). The inward sweep is blocked and the separation exceeds the 75 mm arrival radius. Braking after the empty plan moves the player forward to z −11.30019. Four retries still find no anchor. [Before](before-extra.json.gz) and [after](after-extra.json.gz) include every attempted handover. Swap x and z for the transposed cases. These are controlled requests with an empty busy-cell set. They do not establish how often a match triggers them.

### Separate diagnostic for the next change

Two additional experiments each repeat only those eight starts. They continue the old plan and query a temporary replacement every tick. The first accepts the first available plan and reaches all eight goals, but the two transposed 60 Hz cases touch the wall after switching on tick 44. Requiring the short transverse sweep toward the old grid line to clear first reaches all eight without contact. It switches at tick 16 at 20 Hz and tick 47 at 60 Hz. These experiments run only in the QA driver. Before integrating a handover, avoid asking the pathfinder every frame and check whether the old exit is still safe and relevant when other players or goals move.

## Local cost

The [same timer](../../../../qa/ferrule_nav.cs) ran in four processes with tiered compilation off. Each discarded four warm-up batches, then timed 11 batches of all 16 seats. Values are median batch nanoseconds per steering call, including timestamp overhead. Planning and movement integration are outside each timer.

| Leg | Ferrule 1 | Wheeltrack 1 | Wheeltrack 2 | Ferrule 2 |
| --- | ---: | ---: | ---: | ---: |
| Approach | 207 | 339 | 333 | 406 |
| Departure beside deck | 283 | 1,290 | 965 | 452 |
| Aisle out | 244 | 394 | 270 | 447 |
| Aisle back | 257 | 385 | 275 | 409 |

The measured premium on the affected leg was roughly 0.5–1.0 µs per call in these pairs. The other three legs overlapped. Baseline timing drift was substantial. Use this local comparison as a rough scale only. The [raw batches](controls.json) also record each route's tick and contact totals.

The second comparison restricted the benchmark processes to logical processor 4 and set the .NET processor count to one. The same route, warm-up and batch lengths produced much less variation.

| Leg, pinned | Ferrule 1 | Wheeltrack 1 | Wheeltrack 2 | Ferrule 2 |
| --- | ---: | ---: | ---: | ---: |
| Approach | 65.4 | 63.7 | 65.5 | 64.1 |
| Departure beside deck | 69.3 | 198.0 | 201.2 | 69.0 |
| Aisle out | 64.6 | 64.3 | 64.3 | 65.6 |
| Aisle back | 63.4 | 62.2 | 62.7 | 63.2 |

On that processor the extra work was about 129–132 ns per affected steering call. Across 16 simultaneous departures that would be roughly 2.1 µs per simulation step. The three ordinary controls stayed within 2 ns of their paired values. These timings exclude network, planning and rendering work and cannot predict whole-room latency.

## Repeat

Run from the repository root with the two publications available. The first two commands build private runners and regenerate both phases, including Coalclay. Run timing in a quiet interval. The pinned comparison uses Python's psutil module. Choose an available logical processor if index 4 is unavailable on your machine. The last command verifies the archived data offline.

```powershell
$before = '.local-check/ferrule-rack'
$after = '.local-check/wheeltrack-run'
python -B game/qa/wheeltrack_nav.py before $before
python -B game/qa/wheeltrack_nav.py after $after
python -B game/qa/wheeltrack_nav.py bench $before $after
python -B game/qa/wheeltrack_nav.py pinned $before $after 4
python -B game/qa/wheeltrack_nav.py seal .local-check/wheeltrack-nav/sealed
python -B game/qa/wheeltrack_nav.py verify game/verification/arda-worlds/wheeltrack/routes
```
