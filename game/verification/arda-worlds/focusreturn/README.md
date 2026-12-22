# ARDA · Holding Fire during a disconnect · 22 December

[Compare both teams in all five modes, with scope and touch views](index.html) · [Player ZIP](player.json) · [Internal server](internal-server.json)

## What a player sees

Holding Space while firing could put a player back in a match without a new press. When the connection dropped, focus moved from the arena to **Return to game**. Chrome sent the next keyboard repeat to the button and activated it on release. The same issue could start a join or cancel a return.

[The client fix](https://github.com/Davo1005/ARDA/commit/ec49cc5e5da0e3533836c56dffff0e9f402168ea) ignores repeated Space and Enter activations on Join, Return, Cancel return and Resume. A fresh press or a click still works. Weapon timing, damage, maps and saved settings are unchanged. [Archive comparison](comparison.json) found one changed player web file plus its two compressed copies.

| Real Chrome input | Previous package | New package |
|---|---:|---:|
| Unrequested returns in ten live seat tests | 10 | 0 |
| Unwanted activations in eight button tests | 6 | 0 |
| Successful deliberate button actions | 12 | 12 |
| Correct 3× scope resets and fresh aim | 6 | 6 |
| Emulated touch returns without drift | 4 | 4 |

The [old button events](old/buttons/summary.json) include four unintended connection checks and two cancellations. The [new events](new/buttons/summary.json) show the same repeats suppressed. The two test groups measure different sequences.

## What was exercised

* The [lobby](new/lobby.json) retained personal choices through 15 account round trips at 1280, 390 and 320 pixels. A keyboard player and a touch player alternated hosting. Ranked used ten verified accounts. Eight joined as protocol clients and two played through the browser UI.
* In Casual, Ranked, Zone Control, Relay Run and Gun Game, each team held movement and fire through a real tab switch, resumed and lost the socket. A repeated Space press reached Return on both versions. The fixed build waited for a fresh press. All ten players in the corrected trials regained their own seat, team and round. The M4A4 Cable Crossing finish, magazine and separate sound choices survived. Ambient sound and footsteps began off. Finish selection used the game's isolated simulator.
* The [AWP trials](new/scope/summary.json) covered a tab switch, keyboard focus change and socket return. The [640 × 320 trials](new/touch/summary.json) exercised two held touch pointers, a stale drag, the M4A4 and the 3× optic. Physical phone and speaker checks remain open.
* [New maps](worlds.json) matched the [previous results](previous-worlds.json) for both teams across 24 maps. There were 384 unexposed starts, 3,072 races, 150 cover cases, 2,211,840 visibility samples, 2,368 fixed bot visits and the same six pursuit contacts.
* [Seventeen rooms](rooms.json) recorded 1,332 shots and 102 reloads. [68 seat returns](handoff.json), [5v5 and 8v8](wss.json), [ten Ranked profiles and three restores](recovery.json) passed on local test services. Both [native runs](pair.json) covered 96 transition cases and 4,896 reload cases apiece.
* An internal rebuild initially timed out waiting for the other player to see a reload. A [controlled delay](reload-gap.json) reproduced a way to miss the action. The peer saw 11 rounds while the shooter still showed 12. R sent no command until the shooter's button was ready. QA now waits for that local update and checks exactly one reload command. The 9-second timeout is unchanged. Two further [concurrent internal trials](mail-repeats.json) passed. The initial run did not record the shooter's HUD, so the original cause remains uncertain. Both [rebuilds](reproduced.json) matched their archives byte for byte.

## Local package

The build machine keeps `../ARDA-Verified-ec49cc5/player/ARDA-local-web-ec49cc5e5da0.zip` and its checksum. Player SHA-256 is `f6fda8eb704c35df21910012996d82c81ff507bd4a4e7e557b26073e3dd276c6`. Keep `../ARDA-Verified-a602620/` for rollback. [Setup and isolated profiles](../../../../context/TECHNICAL.md#verify-a-checkout) explain the separate launchers. The public site still requires distribution permissions, the founder's hosting and mail settings and independent external tests.

From a full checkout, use `python -I -B game/qa/focusreturn_check.py` offline or add `--port 5081` to compare all 67 pinned files, modes and map revisions. For a fresh browser run on a verified extracted ZIP, use Python with Playwright, Chrome and the .NET 10 runtime. Each command uses disposable game data and a new output directory.

```powershell
python -B game/qa/frontdoor_lobby.py PLAYER .local-check/check-lobby
python -B game/qa/focusreturn_modes.py PLAYER .local-check/check-modes
python -B game/qa/focusreturn_buttons.py PLAYER .local-check/check-buttons
python -B game/qa/focusreturn_touch.py PLAYER .local-check/check-touch
python -B game/qa/focusreturn_scope.py PLAYER .local-check/check-scope --receipt game/verification/arda-worlds/focusreturn/player.json
```

Use `--reference` for the modes and button runs on the previous ZIP. For the previous scope run, use its own player receipt. CO accepted this local P0 fix. QA will repeat the concurrent and serial timing tests at freeze.
