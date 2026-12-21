# Glaze Circuit · The kiln walk and both teams

The [comparison](regression.json) covers Pinroll and Seedrise on ports 5081 and 7288. The only new world revision was Glaze Circuit, from `d5069526366c` to `a2014da659bd`. The browser fetched each arena and assembled the standard combat scene. All 24 layouts, 814 meshes, 664,520 faces, 966 placements and material tables matched [Pinroll](../../pinroll/checks/regression.json). Glaze Circuit kept 40 meshes and 30,132 faces, including 621 on the rack. Outside the bowl story, **Seed tray** and **Sorting belt** kept their camera positions, clues and walking clearance.

## The kiln

Both teams crossed the 1 m deck, reached cover and returned to ground level. Eleven pieces of cover remain. The closest new cover to any start was 2.408 m away for Cyan and 12.2 m for Amber. All 16 pursuit runs arrived without contact. Across 96 fixed visits the bots made 78,187 updates without touching a wall. Every one of the 36 patrol turns needed just one plan.

| Four team and stance circuits | Result |
| --- | ---: |
| Routes | 112 |
| Room visits | 16 |
| Crossings | 16 |
| Sight checks | 40 |
| Camera returns, including the kiln walk | 64 |
| Largest camera or spawn return error | 2 mm |

Two existing scripted turns still need a second plan. Both crouched walkers reach the northeast studio corner at x = −15.05 and z ≈ 11.60 on the way to Paper hall. Both recover. The standing walkers pass on their first attempt. The paired receipts include the exact requested waypoint and the blocked corner position.

With keyboard and emulated touch, **Paper hall → Moon-jar studio → Drying rack → Kiln courtyard** resumed at the saved checkpoint, retained completion across reload and replayed. Both outposts allowed one metre forward travel, postcards at both zooms and both route exits. A timed input can end at different coordinates across runs. Each run checked restoration against its own saved position and heading. Chrome emulated touch at width 320. Desktop width was 1,120 for the outpost tests.

## Sight and combat

Both releases agreed over 29,394 positions on 32 opening routes. Of 128 races, Cyan reached the deck first 66 times, Amber 59 times and three ended level. The two moving sight recordings kept 4,736 clear samples out of 92,160. Two partly overlapping fixed-start tests used 124,696 and 129,056 shots respectively. Neither caused damage.

The [Goldleaf interception](../../goldleaf/README.md#who-took-the-shot) persists. At ticks 29–38, Cyan 1 aiming at Amber 6 hits parked Amber 2. A direct aim at Amber 2 first clears the obstruction at tick 37. This occurred under both assignments. At the same times in the duel, the intended target takes the hit.

| Moving test | Shots | Intended hits | Interceptions |
| --- | ---: | ---: | ---: |
| Duel | 488 | 68 | 0 |
| Occupied room | 488 | 48 | 20 |
| Remove one other seat | 6,832 | 692 | 260 |

Classic and Gun Game each ran twice per release for 90 seconds. Every room recorded three device users. Bot impacts ranged from 15 to 20 before and nine after, with 1,062–1,426 snapshots before and 937 after. The original frame schedules are unavailable. To control the clock, the test crossed both server assemblies with both content trees, using eight schedules in each mode. All 64 runs matched the other builds at the same schedule. These controlled comparisons leave the cause of the independent room totals open.

## Across all worlds

| Test | Per release |
| --- | --- |
| Access | 384 starts, 150 cover positions, 96 deck rays and 31 active rooms |
| Fixed visits | 2,368 arrivals across 1,963,292 updates without wall contact |
| Pursuit | 384 arrivals, six existing contacts and no empty plans |
| Opening races | 3,072 outcomes |
| Moving sight | 276,480 positions and 596,852 clear samples among 2,211,840 |
| Guides | 22 walks, 76 stops, 9,002 matching camera frames and 98 saved states |
| Travel | 286 paths and 196,788 matching frames |
| Drawing | 480 static views, 139,152 floor checks and 48 lighting headings |

The browser compared static renders with the previous renderer. The candidate also matched unculled and cached camera views at both lighting headings. For Glaze Circuit the 20 views used 540 draws, 1,010 ranges and 1,068,135 vertices in each renderer. The [audio test](../../../../qa/frontline_audio_check.py) started with ambience and footsteps off, checked saved choices, isolated footsteps, silent turns, mute and tab navigation. This pass used the settings and exploration views.

## Reproduce

Use Python with assertions enabled, Chrome, Playwright, Pillow, .NET 10 and Node 22 or newer. Publish Pinroll and Seedrise separately, serving the directories at the corresponding URLs. Run the [driver](../../../../qa/seedrise_checks.py) from the checkout root with a fresh scratch directory.

```powershell
python -B game/qa/seedrise_checks.py .local-check/pinroll-live .local-check/sprout-live .local-check/sprout-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7288
```

The native suite binds the bot fixture to each published assembly. The Glaze tests use that fixture and the [signed replay](../../../../qa/GlazeArrivals/run.py). For split runs use `--suite native`, then `--suite glaze`, `--suite browser` and `--suite verify`. Verification writes `verified/regression.json` in scratch. Keep the published folders and the checkout on the same code as the recorded comparison.
