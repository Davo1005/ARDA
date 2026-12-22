# ARDA · Finding Play after a declined return

December 22 in Yerevan · [Compare the real browser panels](index.html) · [Player archive](player.json) · [Internal archive](internal-server.json)

A player who opened Settings, Friends or Loadout could see Return to game. When another tab took the same seat first, the message pointed to **Join room**. The actual **Play** button stayed hidden in Game. The browser could not give it keyboard focus.

[The messages](https://github.com/Davo1005/ARDA/commit/67dab8fde31d1243c087aa0f7ea2f53cef96d072) now tell someone already playing in another tab to continue there. They name Play for an open seat. [The focus fix](https://github.com/Davo1005/ARDA/commit/bd8c0217bf86e47079250cd8684011d692fb70c2) opens the panel containing the next action before focusing it. A temporary connection problem keeps Return available on the current panel. The invited-room and account access actions keep their own labels.

## In the game

For each panel, two local verified accounts started a Harbor duel. One disconnected, opened a second tab with the same return and rejoined from the first. We pressed Return in the other tab. The table counts immediate visibility and focus before any workaround.

| Panel | [Before](prior/panels.json) | [After](current/panels.json) | Captures |
|---|---:|---:|---|
| Settings | 0/2 | 2/2 | [Before](prior/panels/cyan-settings.png) · [After](current/panels/cyan-settings.png) |
| Friends | 0/2 | 2/2 | [Before](prior/panels/cyan-friends.png) · [After](current/panels/cyan-friends.png) |
| Loadout | 0/2 | 2/2 | [Before](prior/panels/amber-loadout.png) · [After](current/panels/amber-loadout.png) |

After the winner left deliberately, the second tab joined the same room with a fresh seat, and the opponent saw its first shot. The earlier build needed a manual switch to Game. The updated tests used a click on Cyan and Enter on Amber. The images mask temporary names, room codes and room details.

* In a separate test, [both admission orders](current/summary.json) matched the [earlier seat behavior](prior/summary.json). Both identity checks were pending. The test released them in opposite orders for the two teams. The losing tab cleared its own return. Play could not take the occupied seat. The winner fired once, returned again with 11 rounds, fired once more, then left. Only then could the other tab enter. Each run checked shots, ammunition, player counts and sound events.
* On a [320 × 700 touch viewport](retry.json), a deliberately failed identity lookup kept the player in Settings or Loadout. A double tap caused no duplicate request. A separate tap after the pause restored each seat. The first test treated the second half of a double tap as a separate attempt. We now check Chrome’s click counts and the single expected failed lookup explicitly.
* [Before](prior/messages.json) and [after](current/messages.json) controller tests used the packaged module. Each ran 22 refusal deliveries and 15 controls, including pending requests, cancellation, blocked storage, late events, bans and explicit exits. Four refusal messages and two client fallbacks changed.
* The [expiry trial](expiry.json) crossed the actual 30-second deadline on both teams. [Narrow sign-in](narrow/summary.json) with storage restored the room. With blocked storage, signing in after expiry still required two more taps and manual entry of the room code.

## Release evidence

* [Archive comparison](comparison.json) found two changed browser modules plus their gzip and Brotli forms. All other 3,139 player and 3,130 internal web files matched. Maps, weapon models, audio assets and game rules carry over. [Both rebuilds](reproduced.json) reproduced their ZIP hashes.
* [Rollback](recovery.json) covers three snapshot restores and ten Ranked accounts. An early message-only build finished its login trials but failed the final receipt comparison when the focus build replaced the active receipt. Its evidence was discarded. The complete run against the final build passed.
* [Both teams on 24 maps](worlds.json) covered 384 unexposed start positions, 2,368 fixed bot visits, 384 pursuits, 150 cover cases, 3,072 deck races and 2,211,840 moving visibility samples. The earlier six pursuit contacts remain. [Movement](movement.json) matched all 7,680 starts and 80 corners. [Sprint and fire recovery](camera/summary.json) showed zero drift in both Harbor trials.
* [17 firearm rooms](rooms.json) recorded 1,332 shots, 102 reloads and [68 returns](handoff.json). [16 competing returns over private WSS](current/wss.json) checked sprinting, jumping, interrupted reloads, late movement and stale shots in full 5v5 and 8v8 rooms. [Player](twoplayer.json) and [server](twoserver.json) each ran two simultaneous 8v8 games on loopback. The input order tests covered 4,992 deliveries, and the corner runs covered 64 rooms.
* Both teams passed all five browser modes. [Audio choices](audio/summary.json) kept ambient sounds and footsteps off by default and retained both saved preferences.

All runs used isolated local installations and disposable profiles. The public site still needs the founder’s address, hosting, access, production mail and confirmation of distribution rights. Physical devices, native Linux and independent external WSS remain open. Repeat the earlier timeout checks at freeze.

## Reproduce

Run from a full checkout with Python 3.10 or newer. The port option checks the live loopback client and map versions. Omit it for a fully offline check.

```powershell
python -I -S -B game/qa/playagain_check.py
python -I -S -B game/qa/playagain_check.py --port 5081
python -I -S -B game/qa/playagain_check.py --port 5080
```

Fresh runs use .NET 10, Node 24, installed Chrome, Playwright, psutil and websockets 15. Point the variables at the verified extracted game, private archive folder and receipt. Choose new output paths outside the game. For the previous client use the returnrace player and receipt and append `--reference` to the first three tests.

```powershell
$game = ".local-check/playagain/checked/player"
$server = "../ARDA-Verified-bd8c021/internal-server"
$receipt = "game/verification/arda-worlds/playagain/player.json"
$out = ".local-check/playagain-repeat"
New-Item -ItemType Directory -Path $out
node game/qa/playagain_messages.mjs $game "$out/messages.json"
python -B game/qa/playagain_tabs.py $game $receipt "$out/tabs"
python -B game/qa/playagain_panels.py $game $receipt "$out/panels.json"
python -B game/qa/playagain_retry.py $game $receipt "$out/retry.json"
python -B game/qa/returnrace_camera.py $game $receipt "$out/camera"
python -B game/qa/returnrace_wss.py $server "$out/wss.json" --checkpoint playagain
python -B game/qa/tickorder_wss.py $server "$out/order.json" --checkpoint playagain
python -B game/qa/cornerrun_wss.py $server "$out/hold.json" --checkpoint playagain
python -B game/qa/cornerrun_wss.py $server "$out/leave.json" --checkpoint playagain --leave
python -B game/qa/lastseat_rooms.py player "../ARDA-Verified-bd8c021/player" "$out/player-rooms.json" --checkpoint playagain
python -B game/qa/lastseat_rooms.py server $server "$out/server-rooms.json" --checkpoint playagain
python -B game/qa/respite_expiry.py $game $receipt "$out/expiry"
python -B game/qa/focusreturn_modes.py $game "$out/modes"
python -B game/qa/respite_narrow.py $game $receipt "$out/narrow"
python -B game/qa/tumbler_audio.py $game "$out/audio" --receipt $receipt
```
