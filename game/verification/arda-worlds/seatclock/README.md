# ARDA · Reconnect timing

December 22, Yerevan time · [Compare the two builds](index.html) · [Player receipt](player.json) · [Internal server receipt](internal-server.json)

Players could see a pause in movement when many recently disconnected seats were waiting for their owners. With 16 active players and 160 held seats, the median periodic session check took **48.019 ms before and 0.394 ms after**. One game tick lasts 50 ms. The comparison measures this check alone on one Windows host.

## What changed

[9f1d82a454b6](https://github.com/Davo1005/ARDA/commit/9f1d82a454b648251b96ea2e7db55ac49f8ce3ed) updates [RoomDirectory](../../../work/full-game/PrismYard.Server/RoomDirectory.cs) and [PlayerIdentity](../../../work/full-game/PrismYard.Server/Identity/PlayerIdentity.cs). The directory runs a session check once a second before advancing rooms. It used to open SQLite and deserialize the entire identity ledger once per binding. It now creates an index by profile after the first successful read of each store during that pass.

Each binding checks its session ID, expiry against the current time and revocation. A failed read closes the affected binding and leaves the next one free to retry. The directory still checks its binding under the lock before removal. Custom session predicates still run. A successful read lives only for one sweep. A storage change during that sweep can reach an idle seat on the next pass. Explicit logout revokes matching seats directly. Joins, commands, returns and exits still perform fresh checks.

## Measurements

We compiled the same test against the packaged DLLs from the [earlier release](../cornerrun/player.json) and this release. Each pass put the same 16 identities in 11 successive rooms. The test first released old seats deliberately, then repeated with reconnect holds. It measured 11 calls per population in each of three runs per build. We alternated the build order between comparisons. Each number below is the median of all 33 calls in milliseconds.

| Active | Held | [Prior](prior/sessions.json) | [Updated](current/sessions.json) |
| ---: | ---: | ---: | ---: |
| 16 | 0 | 6.036 | 0.375 |
| 16 | 80 | 34.838 | 0.435 |
| 16 | 160 | 48.019 | 0.394 |

The [authority test](../../../qa/TickOrderChecks/SeatAuthority.md) checked 23 bindings across three disposable stores plus a three-seat transient failure case. [Prior](prior/authority.json) and [updated](current/authority.json) results agreed through nine checkpoints. Revoking one session left other sessions of its owner and other profiles intact. A deleted session could not equip a weapon before the next periodic check. The test also restored an unreadable store between bindings and verified the second binding succeeded.

### Gameplay timing over private WSS

Each build in a row covers 16 full 5v5 or 8v8 rooms in Yerevan and Melbourne. The runs used the same movement schedule, M4A4 or knife, one plain socket per room and compression on the others. Both builds passed all 64 corner contacts apiece, including braking, crouching and releasing Shift. Runs alternated the order of the two builds. Each started a fresh server and kept 16 synthetic identities for the duration of that run.

| Exit and run | Previous peak | Updated peak | Previous intervals ≥100 ms | Updated intervals ≥100 ms |
| --- | ---: | ---: | ---: | ---: |
| Explicit 1 | [84 ms](prior/leave1.json) | [67 ms](current/leave1.json) | 0 / 427 | 0 / 431 |
| Empty 1 | [163 ms](prior/hold1.json) | [66 ms](current/hold1.json) | 13 / 417 | 0 / 432 |
| Empty 2 | [142 ms](prior/hold2.json) | [71 ms](current/hold2.json) | 13 / 414 | 0 / 431 |
| Explicit 2 | [89 ms](prior/leave2.json) | [66 ms](current/leave2.json) | 0 / 431 | 0 / 430 |

Across the two runs with empty close reasons, 26 of 831 matched movement intervals previously reached 100 ms. With the change, none of 863 did. The maximum fell from 163 ms to 71 ms. Intervals are differences between consecutive server timestamps after matching player states on all seats. They include the other work of advancing the rooms. The results do not estimate Internet latency or performance at other host sizes. The original deadlines, socket comparison and contact checks stayed in place.

Across [run 1](orders-1.json), [run 2](orders-2.json) and [run 3](orders-3.json), all 4,992 ordered deliveries across 24 rooms agreed on equip, fire and reload. The two clients in [Yerevan before](prior/summary.json) and [after](current/summary.json) applied 43 state changes in order, with nine shots and eight reloads in each trial. The same-millisecond pairs varied with scheduling. The [outbox replay](current/outbox.json) yielded exactly the earlier results for all 1,476 scripts and 16,580 delivery patterns.

## Release checks

* [30-second returns](expiry.json) expired on both teams at 30,043 and 30,050 ms. The client refused an occupied seat, accepted a fresh one when available and rotated the return proof. All 109 monitored frames showed the right hand and ammunition.
* [24 maps](worlds.json) matched the earlier baseline. Both teams covered 384 spawn seats, 2,368 bot visits, 384 pursuits, 3,072 deck races, 150 cover positions and 2,211,840 moving sight samples. No spawn seat was exposed. [Movement](movement.json) agreed on all 7,680 start trajectories and 80 corner cases.
* [17 firearm rooms](rooms.json) covered 1,332 shots and 102 reloads. [68 authenticated returns](handoff.json), [private HTTPS and WSS](wss.json), a restart, both full team sizes, [4,896 reload transitions](lives.json) and [both archives](pair.json) passed.
* The [rebuild](reproduced.json) reproduced both ZIP hashes. The [archive comparison](comparison.json) found all 3,145 player web files and all 3,136 internal server web files identical to the previous build. The [isolated rollback](recovery.json) retained ten Ranked profiles, results and same-origin sound choices.
* Held Fire, keyboard focus, switching and seat returns passed for both teams in [Casual](modes/casual/summary.json), [Zone Control](modes/zone-control/summary.json), [Relay Run](modes/relay-run/summary.json), [Gun Game](modes/gun-game/summary.json) and [Ranked](modes/ranked/summary.json).
* [320 px Chrome](narrow/summary.json) covered expired return, sign-in and a fresh seat with local storage available or blocked. [Audio preferences](audio/summary.json) survived two returns and a mute change from another tab. Background sound and footsteps start off. Chrome was muted during capture. With storage blocked, returning after both timeout and sign-out required two extra taps and re-entering the room code. With storage enabled, the draft returned automatically.
* Two 8v8 games ran simultaneously in Yerevan and Tokyo on each [player](twoplayer.json) and [internal server](twoserver.json) package. Both packages passed four waves per room with mixed plain and compressed frames, team-only markers, canceled reloads, 32 prompt returns, four replacements and four fresh seats after timeout. These concurrent rooms used loopback WebSockets. The separate action and timing tests used WSS.

No public deployment took place. The public address, hosting, production mail and distribution permissions remain open. External clients, a physical phone, speakers and native Linux still require independent verification.

## Replay

Use a full checkout for the offline PowerShell commands. Add a loopback port to check the running client and all world revisions.

```powershell
python -I -S -B game/qa/seatclock_check.py
python -I -S -B game/qa/seatclock_check.py --port 5081
python -I -S -B game/qa/seatclock_check.py --port 5080
```

For live comparisons use .NET 10, Chrome, Playwright, psutil and websockets 15. See the [session fixture](../../../qa/TickOrderChecks/README.md) for native commands. Choose fresh outputs outside the extracted game. The scripts use disposable local data.

```powershell
$game = ".local-check/seatclock/player"
$server = "../ARDA-Verified-9f1d82a/internal-server"
$receipt = "game/verification/arda-worlds/seatclock/player.json"
$out = ".local-check/seatclock-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/cornerrun_wss.py $server "$out/exit.json" --checkpoint seatclock --leave
python -B game/qa/cornerrun_wss.py $server "$out/hold.json" --checkpoint seatclock
python -B game/qa/tickorder_wss.py $server "$out/actions.json" --checkpoint seatclock
python -B game/qa/tickorder_camera.py $game "$out/camera" --receipt $receipt
python -B game/qa/respite_expiry.py $game $receipt "$out/expiry"
python -B game/qa/focusreturn_modes.py $game "$out/modes"
python -B game/qa/respite_narrow.py $game $receipt "$out/narrow"
python -B game/qa/tumbler_audio.py $game "$out/audio" --receipt $receipt
python -B game/qa/lastseat_rooms.py player "../ARDA-Verified-9f1d82a/player" "$out/twoplayer.json" --checkpoint seatclock
python -B game/qa/lastseat_rooms.py server $server "$out/twoserver.json" --checkpoint seatclock
```

For the earlier build select `cornerrun` and its verified folders. To match the timing comparison use explicit, empty, empty, explicit closes. Within each pair run the previous version first on the first and third pairs. Keep other load low during timing runs.
