# Kiln walk, returns and bowl repair

Fifthnote and Kilnmark follow the same 42.793 m route from the paper hall approach, around the east door, past the jar and rack, through the courtyard and back. The route and movement records match across editions. These tests cover movement, torso lines and progression. Image comparisons are separate.

- The published Explore camera ran 430 standing or 857 crouched updates in each direction. W stays down, C selects crouch and the last time step of each leg is shortened to end exactly on the guide point.
- The server moved one player per team and stance at 60 Hz, steering to within 2 mm of each waypoint. All eight directed traversals cleared the walls. The tightest radius-adjusted horizontal gap was 34.38 mm by block 56. All 44 inspection approaches, including the outside view of the copper repair and both courtyard angles, kept at least 358 mm free. Each player returned within 2 mm of spawn.
- Twenty-four level torso lines were clear through the two doors and the inside aisle. The other 24 measured the expected cover entry at the drying rack, south wing and west jamb. The opposing sides of the rack line meet different solids, blocks 41 and 46.
- Each of the sixteen spawn seats ran production bot steering independently to assigned points in both directions and back to spawn. All 416 legs arrived within 0.5 m on one plan each with no wall contacts across 38,841 ticks. The separate established patrols completed 18 turns per team. These are prescribed goals. The crouched north-east corner fixture still needs its six-node retry on both teams, unlike the fixed guide path.
- Goldleaf’s original Chrome test played both collection orders on desktop and emulated touch. It checked the stamp, repair, planting, before/after switch, start again, camera restoration, dismissal and reopening. Five of the 36 paired browser observations had final yaw rounding of one or two floating-point units at the planting step, at most 5.56 × 10⁻¹⁷ radians. All other fields matched. The test retains both browsers’ raw values. It did not restart the browser.
- The established checks compare 29,394 signed samples, 128 races and 7,808 accepted shots. They retain the independent walking and parked cases. On both deck assignments the line aimed from Cyan 1 at Amber 6 reaches parked Amber 2 on ticks 29–38. A direct line to Amber 2 opens on 37–41 and 57–60.

## Repeat

Use the two published server folders, matching live endpoints, Python with Playwright and Chrome, .NET 10 and Node. Run from the repository root.

```sh
python -B game/qa/kilnmark_routes.py before .local-check/fifthnote-run http://127.0.0.1:7101
python -B game/qa/kilnmark_routes.py after .local-check/kilnmark-run http://127.0.0.1:7102
python -B game/qa/kilnmark_routes.py seal .local-check/kilnmark-nav/proof
python -B game/qa/kilnmark_routes.py verify game/verification/arda-worlds/kilnmark/routes
```

The first two commands regenerate the full native ledgers, gallery captures and browser checks in `.local-check/kilnmark-nav`. The archive keeps one shared copy of equal route and return data, both tour files, plus the existing arrival comparison. The last command rechecks counts, clearance and canonical JSON hashes from the archive without either server.
