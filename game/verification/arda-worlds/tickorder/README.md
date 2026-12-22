# ARDA · Actions within the same millisecond

December 22, Yerevan time · [Chrome captures and 11 pairs of actions](index.html) · [Player package](../cornerrun/player.json) · [Internal server](../cornerrun/internal-server.json)

The two clients applied every observed switch, shot and reload in order. In separate full rooms, all 4,992 expected ordered messages reached their destinations. A timestamp alone cannot identify a broadcast. This checkpoint changes the test reader and adds tests. The running game, sound settings and both archives remain at [e85cd5d17d88](https://github.com/Davo1005/ARDA/commit/e85cd5d17d8834516a482bfe395564455d1d9db5).

## What the players saw

In a two-player Yerevan room, Chrome sent trusted K, 1, Space and R key events. The test read the WebSocket state separately from the game's audio update and instrumented the held model at render time. Both clients applied 43 changes and produced the expected 35 cue events each. The shooter fired nine times and completed eight reloads. Five knife-to-M4A4 switches and six shot-to-reload pairs shared a server timestamp. The server recorded the first pair at 2,052 ms. The corresponding rendered frame already showed the M4A4.

[Before](camera/before.webp) · [Knife](camera/knife.webp) · [After the first pair](camera/paired.webp) · [Reload](camera/loading.webp) · [Final shot](camera/after.webp) · [Browser data](camera/summary.json)

The screenshots show selected frames from one run. Display refresh can combine several state changes into one frame. Chrome output was muted. Cue events and preserved default preferences do not verify audible output on physical speakers.

## Full-room delivery

Each run used 5v5 and 8v8 rooms in Yerevan and Melbourne. Sixteen temporary accounts used local verification mail. One actor used a plain WebSocket payload and every other seat negotiated permessage-deflate over WSS. All seats moved. A player from each team switched four times, fired, reloaded, waited for all clients to see completion, fired again and drew the knife. The order of the two actors’ actions varied with scheduling.

| Run | Rooms | Seats | Ordered actions | Deliveries | Adjacent actions at equal ms | Largest server gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [1](orders-1.json) | 8 | 104 | 128 | 1,664 | 36 | 107 ms |
| [2](orders-2.json) | 8 | 104 | 128 | 1,664 | 53 | 93 ms |
| [3](orders-3.json) | 8 | 104 | 128 | 1,664 | 38 | 110 ms |

An index in each seat's stream points to a label containing server time, Cyan and Amber step indices, and the number sprinting or crouching. Indices identify exact decoded message strings within that room. No raw socket payloads are saved. Each client must see every step in sequence. All ordered actions must point to the same exact messages in the same order, including pairs sharing a stamp. The offline check deletes a single equip from a copy of each run to test rejection.

## Why the corner reader could fail

The [prior run](../cornerrun/README.md) stopped once when the comparison found no unique match in the current or next frame. Its exact packets are unavailable. Both the [old reader](original.json) and the [updated reader](updated.json) passed a fresh 16-room matrix on the same build. The old failure did not recur during live play. Its cause remains unconfirmed.

The [outbox test](../../../qa/TickOrderChecks/README.md) reproduced a possible false alarm with the real server queue. At 100 ms one client received B, B while a peer received A, B, B. The prior comparison counted B twice. The reader now counts distinct full-precision states, matches only at the current stamp and preserves unread frames. It still rejects two different common states, reversed time, a changed round or spawn, and a match requiring deeper lookahead. The eight-second waits and 500 ms gap checks remain in force.

The [controlled replay](outbox.json) generated 1,476 scripts and 16,580 legal streams. Every one of 36,912 ordered packets survived. The only replacements were 30,786 unread periodic updates. At capacity 32 the queue preserved its sealed prefix and closed on ordered overflow. Of 249,960 stream pairs, the earlier comparison rejected 43,724. Counting distinct matching states resolved 10,748. The other 32,976 remain rejected. These counts describe deliberately constructed schedules. Their frequency in live games is unknown.

## Timing during repeated room changes

Four more runs used fresh private servers in the order below. Each reused the same 16 identities within its own 16-room run. An explicit exit sends the browser's normal `Left room.` reason. An empty reason models a potential reload and can hold a seat for 30 seconds. All 64 rooms passed the corner, contact and stopping checks.

| Exit | Matched frames | Same-ms realignments | Server intervals ≥100 ms | Largest interval |
| --- | ---: | ---: | ---: | ---: |
| [Explicit 1](leave1.json) | 447 | 0 | 0 / 431 | 90 ms |
| [Empty 1](hold1.json) | 440 | 7 | 12 / 424 | 152 ms |
| [Empty 2](hold2.json) | 433 | 9 | 12 / 417 | 147 ms |
| [Explicit 2](leave2.json) | 447 | 0 | 0 / 431 | 82 ms |

The intervals are differences between consecutive matched movement frames. The [direct session test](sessions.json) isolates a separate source of delay. Once per second, the room loop checks all live and held sessions before advancing the rooms. In three independent tests with 16 active seats, median sweep times ranged from 5.98 to 7.12 ms with no holds, 35.59 to 36.34 ms with 80 holds and 47.46 to 50.25 ms with 160 holds. Each median covers 11 calls. Logout, stored expiry and deletion released all affected seats in each pass. Thirteen unaffected players remained per room.

The session sweep alone can take a 50 ms tick. Socket traces also include other work, so the entire gap cannot be attributed to the sweep. Next profile one consistent identity read per store per sweep. Preserve immediate revocation, per-command checks, independent sessions and the full return window. Repeat the same exit sequence, including timing and expiry tests.

## Release regression and replay

The [24-map pass](worlds.json) matched the previous package baseline on both teams. It covered 384 spawn seats, 2,368 bot visits, 384 pursuits, 3,072 deck races, 150 cover positions and 2,211,840 moving sight checks. The [17 firearm rooms](rooms.json) included 1,332 shots and 102 reloads. [68 seat returns](handoff.json) and [private WSS including restart](wss.json) passed. All connections were on loopback. External players, distribution permissions, hosting, physical phone and native Linux remain separate release checks.

Run from a full checkout. The offline verifier uses only Python's standard library. Omit the port for an offline check.

```powershell
python -I -S -B game/qa/tickorder_check.py --port 5081
python -I -S -B game/qa/tickorder_check.py --port 5080
```

For fresh recordings use the matching extracted player and verified archive folders. Use new output paths, .NET 10, Chrome, Playwright, psutil and websockets 15. The scripts start disposable local servers and use synthetic identities.

```powershell
$box = "../ARDA-Verified-e85cd5d"
$game = ".local-check/cornerrun/final/player"
$out = ".local-check/tickorder-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/tickorder_camera.py $game "$out/camera" --receipt "$box/player/verification.json"
python -B game/qa/tickorder_wss.py "$box/internal-server" "$out/actions.json"
python -B game/qa/cornerrun_wss.py "$box/internal-server" "$out/leave.json" --leave
python -B game/qa/cornerrun_wss.py "$box/internal-server" "$out/hold.json"
```

Repeat the final two commands in reverse order with new paths for the four-run comparison. See the [native fixture](../../../qa/TickOrderChecks/README.md) for outbox and session tests. The old reader is preserved at [7dadb35210b8](https://github.com/Davo1005/ARDA/blob/7dadb35210b88abc27f9904eb339a7e3164d6ed7/game/qa/cornerrun_wss.py).
