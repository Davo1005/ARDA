# Goldspoke · through the workshop and back

From the red bicycle, pass between the stand and the bench. Turn toward the rear lamp, cross the threshold and follow the yard west. Turn north at the maple leaf. Leave the studio by its east door, go south into the lane and follow the lamp back to the mechanic.

## Two browser controls

The existing [station walk driver](../../../../qa/station_walk_check.py) ran unchanged on each build with keyboard and emulated portrait touch. All four visits reached the same named stops. The driver hid and reopened the guide, restored progress from the journal, checked the room stamp and an independent city checkpoint, reloaded the completion and started over. No page errors were reported. The guide, progress code, camera, movement controls, physical map, cover layout and original snow markers match byte for byte.

A second test loaded the repair stand from a saved stop-three fixture and used real Explore controls for the entire loop. It reached the yard, entered the studio, came back through the rear door and reached the bicycle again. The fixture sets progress before opening the page. After the game restores that stop, the observer records camera steps without moving the camera or changing its clock.

| Build and input | Distance | X going out | X going back |
| --- | ---: | ---: | ---: |
| Punchmark keyboard | 54.65 m | 23.600 | 23.783 |
| Punchmark touch | 56.09 m | 23.628 | 23.811 |
| Goldspoke keyboard | 54.82 m | 23.682 | 23.759 |
| Goldspoke touch | 55.53 m | 23.594 | 23.727 |

The rear doorway is 1.94 m wide. With the 0.45 m radius, the centre can cross at X 23.10–24.14. The table interpolates the recorded feet at Z 16.50. Each trip stayed on the floor. The real-time samples vary with scheduling. In [the keyboard trace](after-keyboard.json.gz) and [touch trace](after-touch.json.gz), each stop’s zero-based `frame` points to a changed pose in `frames`, stored as X, Y, Z and yaw in radians. Stationary duplicates are omitted. Chrome used a 1120 × 790 desktop and a 320 × 568 emulated touchscreen. No physical phone was tested.

## Native travel and protection

The 24 original Snowline walks matched over 12,212 camera steps. Walking, running and crouching in both directions covered the workshop and three stair lanes. Every stair trial used all ten treads and reached the 1.6 m landing.

The [comparison](comparison.json) records 774,000 native ticks per build. Both teams completed standing and crouching circuits through five rooms, 112 directed route checks and 16 deck or side-lane crossings. Each bot patrol completed all 11 legs on one plan per leg. From the 16 starts in both stances, all 256 opposing seat directions stayed protected. The 256 door returns and 96 shelter returns finished within 2 mm. The 20,441 sampled positions and 128 moving and held assignments preserved all 109 split sight windows.

Four separate 90-second rooms per build used three ordinary bots and a stationary host. Every bot moved and used its device. Punchmark recorded 2,248 playing snapshots, 63 impacts between bots and four on the host. Goldspoke recorded 2,125, 67 and five respectively. Live room event counts vary.

## Earlier timing change near the eastern deck

This separate test starts beside the deck at X 17.47, Z −14.05. It is outside the guided walk. All 16 bots left on a single plan. The first change appears between Clasp and Imprint. Imprint, Punchmark and Goldspoke have identical exit traces. The following numbers are arrival ticks at 60 Hz, counting the first step as tick zero.

| Starting seat | Clasp | Imprint through Goldspoke | Test steering only |
| --- | ---: | ---: | ---: |
| Cyan 1–8 | 95 | 108 | 95 |
| Amber 1–7 | 94 | 105 | 93 |
| Amber 8 | 94 | 94 | 94 |

Cyan 1 stops at X 17.228840, Z −14.056597, within 63.52 mm of the grid point. The first segment toward X 17.2 clears the wall test. The raised deck edge at X 16.95 plus the player radius prevents 1.068 mm of lateral motion. Both the long run and the first grid step fail a straight-line check. Clasp still aims at cell 15. Imprint uses cell 1 for 18 ticks before it aims at cell 15. That short target reduces steering speed. Amber 1–7 use the short target for 15 ticks. The same 15 bots register a single wall contact under both steering behaviours. Amber 8 has a clear line.

[The diagnostic](parallel.json.gz) keeps the original lateral coordinate through the first straight run when the endpoint lies within cell tolerance. It checks the parallel line, the link to the original end and the next turn. The test supplies steering input to the published player physics on this single northbound scenario. It eliminated all 15 contact events. **Goldspoke ships the original steering.** Further tests should include opposite directions, 20 Hz, movement entering the turn, the van and positions on either side of the 75 mm arrival radius.

## Repeat

Run the last command alone to check the saved records with Python. Full reproduction uses .NET 10, Node, Chrome, Python and Playwright. Publish the paired builds in the directories below and run their local servers. Change the paths and origins to match the two builds in use. The capture step runs the original walk, Snowline trails, Frostwheel arrivals, lane probes and live bot rooms locally. The historical replay is optional when the Clasp and Imprint binaries are unavailable. In that case sealing uses the archived historical lane and trace files.

```powershell
$qa = 'game/qa/goldspoke_nav.py'
$work = '.local-check/goldspoke-nav'
python -B $qa capture $work --publications .local-check/punchmark-print .local-check/goldspoke-loft --origins http://127.0.0.1:5081 http://127.0.0.1:7032
python -B $qa history $work --publications .local-check/clasp-release .local-check/imprint-press
python -B $qa seal $work "$work/report"
python -B $qa verify game/verification/arda-worlds/goldspoke/routes
```
