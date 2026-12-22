# ARDA · Weapons during delayed updates

December 22 in Yerevan · [Compare the game frames](index.html) · [Client change](https://github.com/Davo1005/ARDA/commit/5be4d56632c1b0b0b23d94050a014db7efc31d13) · [Previous player](../playagain/player.json)

The player saw the M4A4 and a warning to wait for updates. Other players saw three weapon changes ending with an AWP. An ally also received a team marker. The keyboard controls for the knife, marker and shot were already paused. The number keys, wheel, rack and team button could bypass that pause.

The [client](../../../work/full-game/PrismYard.Server/wwwroot/client.js) now checks whether the last state is at least 500 ms old before sending a selection or marker. It still sends the stop command. The [rack](../../../work/full-game/PrismYard.Server/wwwroot/loadout-hud.js) stays open after a refusal. Only a successful selection starts the wheel delay. On the first state after the interruption the client discards touches started during the pause. The player can issue new commands immediately.

## What the other seats saw

In Yerevan we delayed only incoming state events for one player in a real 2v2 room. The socket stayed open. The test delivered the saved events in their original order about 1.58 seconds later. Each side took a turn. All three other clients kept receiving live state. In a separate Harbor duel we held the scope and crouch buttons individually from the warning until after recovery.

| Measured across both teams | [Previous](gap/prior/summary.json) | [Current](gap/current/summary.json) |
|---|---:|---:|
| Selections during the pause | 6 | 0 |
| Team markers during the pause | 2 | 0 |
| Late scope and crouch activations in Harbor | [4](prior-hold.json) | [0](current-hold.json) |
| New weapon changes after recovery | 10 | 10 |
| New markers seen by teammates | 4 | 4 |
| Markers seen by opponents | 0 | 0 |
| Requested shots after recovery | 2 | 2 |

Each observer agreed on the next selection and ammunition. The M4A4 kept all 12 rounds until the fresh shot. All four new scope and crouch taps worked. The first measurement attempt started the hint observer on the sign-in screen. Both recorded runs start observation with the actual state pause.

## Switching tabs under fire

* In [Yerevan](tabs/current/summary.json), two Chrome players took turns switching away with movement, crouch, the 3× AWP scope and Fire held. On returning they were standing, stationary, at 1× with four rounds loaded. The two shots opponents fired while the tab was hidden produced no delayed sound. New presses produced the second shot and a knife sprint with a movement multiplier of 1.18. [Prior run](tabs/prior/summary.json).
* At [Depot](touch/current/summary.json) we interrupted three simultaneous contacts at 640 × 320. Six old releases produced no additional shots. Fresh drags, two distant knife misses and four requested AWP shots matched the remote observations. [Prior run](touch/prior/summary.json).
* We repeated [movement](reset/drive/summary.json), [fire](reset/fire/summary.json) and [scope](reset/scope/summary.json) across brief incoming gaps. We also repeated [camera recovery](camera/summary.json), [both admission orders](current/summary.json), [six panel recoveries](current/panels.json), [narrow touch retries](retry.json) and [expiry](expiry.json). The camera stayed still in both return trials. [Sound](audio/summary.json) retained saved choices with ambient audio and footsteps off by default.

## Package checks

| Build | SHA-256 |
|---|---|
| [Player](player.json) | `c14f840bf76e9a8db3be9b497ebd7072ab7df7abac5eee48e980e5c74bd72d59` |
| [Internal server](internal-server.json) | `43968485cb26a4a49ddaf93c655cbfb7cce5ed46eeb2c4d1af03490b995d1999` |

* [Both rebuilds](reproduced.json) were byte identical. The [web changes](comparison.json) were two scripts and their compressed copies. Weapon models, map data and server rules stayed the same. [Rollback](recovery.json) covered ten Ranked profiles and three restorations.
* [24 maps](worlds.json) passed both teams, 384 starting positions, 2,368 bot visits and 2,211,840 visibility samples. No spawn was exposed. The six existing pursuit contacts remain in the baseline. [Movement](movement.json) matched 7,680 prior trajectories and 80 corner cases. The first second from rest covered 5.40 m walking, 2.85 m crouching, 7.22 m sprinting and 8.52 m sprinting with the knife.
* [Casual](modes/casual/summary.json), [Ranked](modes/ranked/summary.json), [Zone Control](modes/zone-control/summary.json), [Relay Run](modes/relay-run/summary.json), [Gun Game](modes/gun-game/summary.json), [17 firearm rooms](rooms.json), 1,332 shots, 102 reloads and [68 returns](handoff.json) passed. In [16 full rooms over local WSS](current/wss.json), 16 players returned and 16 competing requests failed. Neither late shots nor drift occurred. [Player](twoplayer.json) and [internal server](twoserver.json) each ran two simultaneous 8v8 rooms over loopback WS. Three input order runs ([first](orders-1.json), [second](orders-2.json), [third](orders-3.json)) covered 4,992 deliveries in 24 rooms. The [leave](leave1.json), [hold](hold1.json), [hold](hold2.json), [leave](leave2.json) runs covered 64 more rooms.

These were local tests with isolated data. Touch used Chrome emulation. Sound checks observed browser state and cues. Physical phones and speakers, an actual Linux launch, independent external WSS, distribution permissions, production mail and founder-provided hosting and access remain open. Repeat the earlier timeout checks at freeze.

## Reproduce

Run from a full checkout with Python 3.10 or newer. The port option checks the live loopback client and map versions. Omit it for a fully offline check.

```powershell
python -I -S -B game/qa/stillaim_check.py
python -I -S -B game/qa/stillaim_check.py --port 5081
python -I -S -B game/qa/stillaim_check.py --port 5080
```

Fresh runs use .NET 10, Node 24, installed Chrome, Playwright, psutil and websockets 15. Point the variables at the verified extracted game, private archive folder and receipt. Choose new output paths outside the game. For the previous client use the playagain player and receipt. Append `--reference` only to `stillaim_gap.py` and `stillaim_hold.py` and run the two other stillaim tests unchanged.

```powershell
$game = ".local-check/stillaim/player"
$server = "../ARDA-Verified-5be4d56/internal-server"
$receipt = "game/verification/arda-worlds/stillaim/player.json"
$out = ".local-check/stillaim-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/stillaim_gap.py $game $receipt "$out/gap"
python -B game/qa/stillaim_hold.py $game $receipt "$out/touch-hold.json"
python -B game/qa/stillaim_tabs.py $game $receipt "$out/aim"
python -B game/qa/stillaim_touch.py $game $receipt "$out/touch"
python -B game/qa/gapreset_drive.py $game $receipt "$out/drive"
python -B game/qa/gapreset_fire.py $game $receipt "$out/fire"
python -B game/qa/gapreset_scope.py $game $receipt "$out/scope"
node game/qa/playagain_messages.mjs $game "$out/messages.json"
python -B game/qa/playagain_tabs.py $game $receipt "$out/tabs"
python -B game/qa/playagain_panels.py $game $receipt "$out/panels.json"
python -B game/qa/playagain_retry.py $game $receipt "$out/retry.json"
python -B game/qa/returnrace_camera.py $game $receipt "$out/camera"
python -B game/qa/returnrace_wss.py $server "$out/wss.json" --checkpoint stillaim
python -B game/qa/tickorder_wss.py $server "$out/order.json" --checkpoint stillaim
python -B game/qa/cornerrun_wss.py $server "$out/hold.json" --checkpoint stillaim
python -B game/qa/cornerrun_wss.py $server "$out/leave.json" --checkpoint stillaim --leave
python -B game/qa/lastseat_rooms.py player "../ARDA-Verified-5be4d56/player" "$out/player-rooms.json" --checkpoint stillaim
python -B game/qa/lastseat_rooms.py server $server "$out/server-rooms.json" --checkpoint stillaim
python -B game/qa/respite_expiry.py $game $receipt "$out/expiry"
python -B game/qa/focusreturn_modes.py $game "$out/modes"
python -B game/qa/respite_narrow.py $game $receipt "$out/narrow"
python -B game/qa/tumbler_audio.py $game "$out/audio" --receipt $receipt
```
