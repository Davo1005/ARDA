# ARDA · Changing pace at a corner

[Try the Armenian comparison](index.html) · [Player](player.json) · [Internal server](internal-server.json) · [Original sprint tests](../runningfire/README.md)

We found that **releasing Shift while keeping W pressed** could skip contact with a corner. This happened in two full Melbourne 8v8 rooms on [2cc82dbc1045](../runningfire/player.json), once with the knife and once with M4A4. Braking or crouching just before reaching cover could produce the same error in controlled simulations. All sampled endpoints could still be legal. The problem was the path between them.

[Player.Move](../../../work/full-game/PrismYard.Server/Player.cs) in [e85cd5d17d88](https://github.com/Davo1005/ARDA/commit/e85cd5d17d8834516a482bfe395564455d1d9db5) keeps ground steps at most 1/60 s for moving players on maps with obstacles. The limit stays in effect through acceleration, walking, crouching and braking. Scripted bot inputs retain their original timing. The first revision handled crouching and residual sprint speed but missed the transition into walking. The final version covers that transition too. The [archive comparison](comparison.json) confirms all client files, including weapons, maps and audio, are unchanged.

## Replaying identical inputs

The [native runner](../../../qa/CornerRunChecks/README.md) starts at Yerevan Amber 0 and Melbourne Cyan 6 with slot 35 or 19. The four actions are continuous sprint, brake, crouch while moving and walk. Each one-second run uses 10, 20, 60 or 240 Hz or a repeating sequence of 13, 43, 7, 84, 35 and 18 ms. A command splits a step at the precise input time. Each of the 80 fixed cases was repeated three times.

| Measurement | [Previous](prior/bench.json) | [Current](current/bench.json) |
|---|---:|---:|
| Missed contacts in 80 fixed cases | 20 | 0 |
| Inputs where schedules disagreed on contact | 613 of 1,332 | 0 of 1,332 |
| Additional timed trials | 6,660 | 6,660 |

For the three transitions we moved the input one millisecond at a time over 111 possible times per combination. Braking early enough can correctly stop the player short. The 60 and 240 Hz traces matched their respective previous traces throughout. A separate [start comparison](starts.json) reproduced all 7,680 original sprint trajectories with both weapons across all 24 maps.

## Full rooms

We used the two internal ZIPs with temporary certificates, local test mail and 16 isolated accounts. Each run filled 16 rooms sequentially, four 5v5 and twelve 8v8. Yerevan Amber 0 ran at both sizes. Melbourne Cyan 6 only exists in 8v8. Every seat moved. The observed player and the other team received compressed and plain WSS respectively. We compared each full roster at matching snapshots before rounding positions. The test requires a stationary suffix of at least 300 ms and rejects a position inside the expanded cover footprint.

[Earlier run](prior/load.json) · [Updated run](current/load.json) · [Earlier repeat](prior/serial.json) · [Updated repeat](current/serial.json)

| Run | Size | Recorded contacts | Shared frames | p95 gap (ms) | Max gap (ms) | CPU ms/s |
|---|---|---:|---:|---:|---:|---:|
| First · prior | 5v5 | 4/4 | 113 | 63 | 107 | 281.83 |
| First · prior | 8v8 | 10/12 | 324 | 64 | 132 | 316.84 |
| Repeat · prior | 5v5 | 4/4 | 112 | 63 | 111 | 374.03 |
| Repeat · prior | 8v8 | 10/12 | 327 | 64 | 151 | 435.54 |
| First · current | 5v5 | 4/4 | 112 | 63 | 128 | 306.7 |
| First · current | 8v8 | 12/12 | 323 | 64 | 144 | 394.71 |
| Repeat · current | 5v5 | 4/4 | 112 | 66 | 127 | 509.04 |
| Repeat · current | 8v8 | 12/12 | 324 | 64 | 154 | 494.64 |

The earlier build recorded 28 of 32 expected wall contacts. The new build recorded 32 of 32. The two earlier misses in the repeat were a Melbourne crouch and a Yerevan walk, both with the knife. The tables use intervals between common server snapshots. Each JSON report also records the slowest socket read gap per snapshot. The native 20 Hz movement loop for 16 players changing stance took 94.3 µs at p95 in Yerevan and 75.3 µs in Melbourne, up from 72.9 and 53.3 µs in these runs. They include changes to walking and braking. These are measurements on a shared machine.

Each room normally ticks every 50 ms. Accepted inputs can also advance movement. The server can replace an unread periodic snapshot and two timer events can share the same millisecond. Early tests compared arrival order, then used the millisecond alone. We now require identical state across all seats and retain unmatched counts. One candidate attempt could not identify a common payload with a single lookahead. We retained the assertion and repeated the full matrix with diagnostics. Keep this case open for the freeze run. Timestamps and host scheduling vary between live runs. The native tests provide the controlled comparison.

The process CPU figure covers the local server, including runtime startup effects, during movement. WSS tests used this Windows host with other verification work active. The native timing tables measure the movement loop only, with 48,000 ticks per build. Results do not establish external latency or production capacity.

## Camera, controls and release checks

* [Previous camera run](prior/summary.json) and [current camera run](current/summary.json) have three Chrome starts each. The shooter and observer agreed on one contact per run. No camera clipping was observed. The pictures show ordinary Yerevan sprints. The interactive table uses the independent server measurements.
* [Yerevan](pace/yerevan/summary.json) and [Cape Town](pace/cape-town/summary.json) covered both teams, early reload during delayed delivery, Ctrl and C, Shift, knife speed and stopping. Tests used muted Chrome. Background and footsteps remained off by default.
* [Map comparison](worlds.json) preserved both team starts on 24 maps with zero exposed spawn seats, 2,368 bot visits, 384 pursuits, 3,072 races, 150 cover positions and 2,211,840 moving sight samples.
* [Seventeen weapon rooms](rooms.json), [68 seat returns](handoff.json), [local WSS](wss.json), [two native package checks](pair.json), [rebuilds](reproduced.json) and [Ranked restoration](recovery.json) cover the final build.

## Recheck

From a full checkout run `python -I -S -B game/qa/cornerrun_check.py`. Add `--port 5081` or `--port 5080` for local health, map, mode and client checks. Match the installed DLL against the [player receipt](player.json) separately. Follow the [runner instructions](../../../qa/CornerRunChecks/README.md) for the native replays.

For live matches use Python with websockets, psutil and OpenSSL 3 or Git for Windows. Run `python game/qa/cornerrun_wss.py ARCHIVE_FOLDER NEW_REPORT.json --checkpoint cornerrun` on the verified internal server directory containing its ZIP and verification.json. Use `runningfire` for the previous archive. With Chrome and Playwright installed, run `python game/qa/cornerrun_camera.py PLAYER NEW_FOLDER --receipt PLAYER_RECEIPT.json` on a clean player extraction and `python game/qa/runningfire_pace.py PLAYER ANOTHER_NEW_FOLDER` for the controls.

Public hosting, mail settings, independent external players, source rights, physical devices and native Linux remain open. Keep the prior mail and rebuild timeouts on the December 23 checklist.
