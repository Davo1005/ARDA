# ARDA · Movement and fire on reconnect

December 22 in Yerevan · [Compare the game views](index.html) · [Player ZIP receipt](player.json) · [Internal server ZIP receipt](internal-server.json) · [Weapon gallery](../chamberline/index.html)

After a connection loss during an M4A4 sprint, a player could move another **60 cm** without sending any new input. The two Chrome trials on the updated server measured **0 cm**. The comparison page uses positions from the game, with a separate image selector for the three moments in each trial.

## Reproducing the problem

In Harbor, a player held Shift, D and fire through a dropped connection. A second click on Return while the identity lookup was pending caused no second lookup or connection. The player kept the keys down after returning. The client ignored repeated key events, yet the original server still applied residual velocity and recoil.

| Chrome in Harbor | [Previous build](prior/summary.json) | [Updated build](current/summary.json) |
| --- | ---: | ---: |
| Cyan, net displacement after 800 ms | 602.0 mm | 0 mm |
| Amber, net displacement after 800 ms | 603.9 mm | 0 mm |
| Rounds left after returning | 10 | 10 |
| Rounds left after releasing the keys and firing once | 9 | 9 |

The return view uses the first two shots recorded by the server. The test held back two messages from the previous connection until after the fresh shot. Delivering them then changed neither the ammunition display nor the live state. Both builds passed that check. The camera runs use two local players. Simultaneous claims use separate clients in the network test below.

## What changed

[32edc758cd87](https://github.com/Davo1005/ARDA/commit/32edc758cd87830683b1ec48c76b8e1e0e1cc826) changes [the room](../../../work/full-game/PrismYard.Server/GameRoom.Reconnect.cs), [player state](../../../work/full-game/PrismYard.Server/Player.cs) and [movement](../../../work/full-game/PrismYard.Server/Worlds/MovementPhysics.cs).

* A held seat leaves the simulation. It loses horizontal speed and movement intent. A jump retains its height and vertical speed. The player lands once.
* Shot feedback decays for the elapsed room time. A 100 ms absence just after a shot leaves 89 mm of recoil, as expected. A four-second absence leaves none. Holding the seat still cancels an unfinished reload.
* On return, the server uses the room clock to set the earliest valid input timestamp. Movement, jump and shot samples from before that millisecond no longer take effect. A sample at the boundary remains valid. The rules for commands without a timestamp, the regular age limit, equipment, spawn checks and return window are unchanged.

The [native fixture](../../../qa/ReturnRaceChecks/README.md) controlled both clocks. In each build, only one of two simultaneous contenders obtained a seat in all 12 cases. Neither the displaced connection nor the rejected contender could affect the winner. The winner could return a second time. A 29,999 ms return resumed the same player. At 30,000 ms an available seat admitted a new one. In the same life, 250 ms old input, jump and shot samples previously applied six times across both teams. The new server rejected all six and accepted all six fresh controls. See the [previous](prior/native.json) and [current](current/native.json) results.

## Network checks

* [16 earlier](prior/wss.json) and [16 updated](current/wss.json) private WSS games in Yerevan covered both teams in full 5v5 and 8v8 rooms. Each pair of competing requests used one plain socket and one with compression. Every pair received one welcome and one refusal during peer fire. The winner kept the seat, team and ammunition. Both teams saw only their own markers. Four rapid returns previously allowed four extra shots and landings. The new build allowed zero. Fresh movement, jump and fire still reached the other players.
* Separate loopback WebSocket runs put two 8v8 rooms in Yerevan and Tokyo on each of the [player](twoplayer.json) and [internal](twoserver.json) builds at the same time. Each build passed 32 returns, four replacements and four admissions after expiry. [Real-time expiry](expiry.json) also passed in Harbor.
* Three tests of message order covered 4,992 deliveries across [run 1](orders-1.json), [run 2](orders-2.json) and [run 3](orders-3.json). The corner tests covered 64 rooms in four runs with [explicit exits](leave1.json), [held seats](hold1.json), [held seats again](hold2.json) and [explicit exits again](leave2.json). The longest measured gap between matched server updates was 68 ms on this machine. [Authority](authority.json) and [outbox](outbox.json) checks passed again.

## Two browser tabs

[Chrome results](tabs.json) in Harbor on the updated game show a wording issue. The [refusal message](tab-message.png) points to “Join room” while the [button](tab-button.png) says “Play”. The losing tab cleared its own return and left the winner in control.

To repeat, disconnect a player in a two-player match. Open a second tab from the disconnected one so that it inherits the same session storage. Start Return in both tabs. Pause both identity responses, release the first and wait for the opponent to see two active seats. Release the other response. Check the losing tab and close it. Sprint and fire from the winner, disconnect, then return again. Swap the order on the other team. Both orders passed. The full-room WSS test above covers concurrent requests reaching the server.

## Release checks

* [All 24 maps](worlds.json) matched the previous results on both teams. None of 384 starting seats were exposed. We checked 2,368 fixed bot visits, 384 pursuits, 3,072 deck races, 150 cover cases and 2,211,840 moving sight samples. The six previously recorded pursuit contacts remain. [7,680 movement starts and 80 corners](movement.json) matched the prior fixtures.
* [All 17 firearm rooms](rooms.json) and [interrupted reloads](native.json) passed. Chrome covered both teams in all five modes. [Audio checks](audio/summary.json) kept ambient sounds and footsteps off by default and retained two saved choices. [At 320 px](narrow/summary.json), after sign-out and expiry, players with blocked storage needed two extra taps and manual room entry. With storage, the saved draft returned.
* [Rebuilding both packages](reproduced.json) reproduced both ZIP hashes. [Archive comparison](comparison.json) matched all 3,145 player and 3,136 internal web files. [Rollback](recovery.json) verified ten Ranked profiles. The client and weapon models are unchanged.

These are local results. External WSS, physical devices, native Linux, asset rights, production mail and founder-provided hosting are still open. Repeat the mail and build timeout checks on the frozen candidate.

## Replay

With a full checkout and Python 3.10 or newer, check the saved results without network access. The optional port checks the running client files and map revisions over loopback.

```powershell
python -I -S -B game/qa/returnrace_check.py
python -I -S -B game/qa/returnrace_check.py --port 5081
python -I -S -B game/qa/returnrace_check.py --port 5080
```

For fresh captures use .NET 10, Chrome, Playwright, psutil and websockets 15. Use an extracted verified player, the verified internal archive folder and a new output folder outside both. All test accounts are disposable. For the previous build select the seatclock folders and pass `--checkpoint seatclock` to the WSS script.

```powershell
$game = ".local-check/returnrace/player"
$server = "../ARDA-Verified-32edc75/internal-server"
$receipt = "game/verification/arda-worlds/returnrace/player.json"
$out = ".local-check/returnrace-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/returnrace_camera.py $game $receipt "$out/camera"
python -B game/qa/returnrace_wss.py $server "$out/wss.json"
python -B game/qa/tickorder_wss.py $server "$out/actions.json" --checkpoint returnrace
python -B game/qa/cornerrun_wss.py $server "$out/hold.json" --checkpoint returnrace
python -B game/qa/cornerrun_wss.py $server "$out/leave.json" --checkpoint returnrace --leave
python -B game/qa/lastseat_rooms.py player "../ARDA-Verified-32edc75/player" "$out/twoplayer.json" --checkpoint returnrace
python -B game/qa/lastseat_rooms.py server $server "$out/twoserver.json" --checkpoint returnrace
python -B game/qa/respite_expiry.py $game $receipt "$out/expiry"
python -B game/qa/focusreturn_modes.py $game "$out/modes"
python -B game/qa/respite_narrow.py $game $receipt "$out/narrow"
python -B game/qa/tumbler_audio.py $game "$out/audio" --receipt $receipt
```
