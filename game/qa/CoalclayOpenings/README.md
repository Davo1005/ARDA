# Coalclay occupied openings

Run at the ARDA repository root with Python 3.10+ and the .NET 10 SDK. Supply the extracted Threshold player ZIP and a separate scratch folder.

```sh
python -B game/qa/CoalclayOpenings/run.py .local-check/threshold/player .local-check/crossing-coal/verified
```

For a later build, pass its matching player receipt with `--receipt path/to/player.json`. The runner checks the server DLL, inventory, every listed file and the Gyumri revision against the receipt. It compiles against that extracted DLL, repeats the entire matrix in a new process and compares room and camera JSON byte for byte. The room code is unchanged. The checker drives its existing stopwatch at a fixed rate and reads its phase and scores. No network, credentials or services are needed.

## Reading the experiment

Each Classic room fills every seat using normal joins. Each player stands, walks with the native route planner and uses the same default slot 19. The checker tests every directed spawn pairing for both an unobstructed torso sightline and a server pulse. A seat with such an exposure fails the run. Movement, accepted shots, reloads, damage, defeat, respawn and scoring use the game simulation.

The matrix crosses both team sizes (5 and 8), both clocks (20 and 60 Hz), four fire rules, two deck marks, two command orders and two controller profiles. Each team takes one mark a quarter of the deck length from its centre. A is the negative offset and B the positive offset. The teams exchange marks independently of controller order.

Each seat fires once along its approach at one second. This exercises every weapon before the tactical comparisons. Recoil remains enabled. Later shots require a visible opponent. The four rules separate fights during the approach from the effects of waiting.

| Rule | When aimed fire becomes eligible |
| --- | --- |
| push | As soon as an opponent is visible |
| guard | Each actor must have reached the flat deck during its current life |
| wave | A side must have brought five opening-life actors onto the deck |
| rally | At 17 seconds, after the measured first, third and fifth entries |

Each tick uses the same pre-shot positions for all target choices. Room commands then resolve in seat order, with the leading controller first in each seat pair. The two controllers exchange teams. Both normally aim at the nearest visible opponent every 250 ms. In mixed rooms the second controller prioritizes the least healthy visible opponent, breaks ties by distance and uses a 350 ms cadence. Individual shots can still miss or be blocked by the magazine. A player defeated earlier in a tick loses the pending command.

## Evidence

- `summary.json` counts earlier damage, points and deck entries by tactic and size. It reports equal event ticks as ties. An entry comparison is censored if either side missed the rank.
- `rooms.json` retains every scenario. Divide ticks by `hz` to get seconds. `cyanA` and `cyanLead` identify mark A and first command order. For each side, `arrivals` holds ranks 1, 3 and 5. Each seat contributes its first grounded entry on the flat deck before its first defeat. An unobserved entry stays null at defeat, round end or the 24-second cutoff. A shot reducing armor or health counts as damage. A defeat counts as a point and the checker verifies team scores against actual respawns.
- `camera.json`, `push.json`, `wave.json` and `rally.json` contain the guard, push, wave and rally 60 Hz 8v8 scenarios with cyan at A, first in each pair and equal cadence. Each frame lists players in the order of `actors`. The eight fields are x, ground y, z, yaw in radians, spawn sequence, pulse sequence, health and armor. Tick zero records the occupied spawn.

Each fixture is deterministic. Mirrored fixtures share routes and controls. Results measure these scripted openings and cannot estimate player win rates. The wave rule gives the earlier fifth arrival an explicit shooting advantage. Use rally to compare travel timing and push to evaluate damage during the approach. Keep the two comparisons separate.

## Five-seat rotation control

The runner also repeats 32 isolated 5v5 openings on the same DLL. Both teams use the same cyclic window of five of their eight original positions. Each of eight offsets crosses both marks and both command orders at 60 Hz, with equal controllers and immediate fire on sight. The in-memory layout must retain the original blocks and walk surfaces. Offset zero must reproduce all four matching base scenarios exactly. See `rotation.json` for the aggregate and `rotate/rooms.json` for individual rounds. This never edits the published map.
