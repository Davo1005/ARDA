# ARDA · Gun Game under delayed updates

December 22 in Yerevan · [Compare frames](index.html) · [Client change](https://github.com/Davo1005/ARDA/commit/18f2386180efb2162e8519261a903601b53b5c11) · [Previous release](../stillaim/README.md)

Two issues appeared during the automatic sequence M4A4 → Five-SeveN → AK-47. At a 500 ms interruption the warning occupied less space than the normal controls. The buttons moved up and the arena grew, changing the apparent size of the weapon and the position of the aiming point. Returning from a hidden tab before delivery could also play the old shot, impact and weapon change together.

The [controls](../../../work/full-game/PrismYard.Server/wwwroot/client.js) and [layout](../../../work/full-game/PrismYard.Server/wwwroot/yard.css) preserve the original wrapping while the warning is visible. When the tab becomes visible, the client estimates current room time from the last server stamp and local elapsed time. It leaves a 500 ms window for recent events. The [audio engine](../../../work/full-game/PrismYard.Server/wwwroot/game-audio.js) consumes older events silently so they cannot play again. This is a local estimate. Variable network latency can affect which events fall at the boundary. A continuously visible tab still plays newly received effects. No weapon art, firing rate, map, volume setting or server rule changed.

## What changed

| Two teams in Chrome | Previous player | Current player |
|---|---:|---:|
| View changes during four long Depot pauses | [4](effects/prior/summary.json) | [0](effects/current/summary.json) |
| Frames with a resized weapon during those tests | 126 of 4,458 | 0 of 3,573 |
| Shifts of the arena and action buttons in 14 layout tests | [6](size-prior.json) | [0](size-current.json) |
| Late sound events on returning to the tab | [6](desktop/prior/summary.json) | [0](desktop/current/summary.json) |
| Shot numbers heard in a single delayed batch in Yerevan | [1 and 2](burst-prior.json) | [2 only](burst-current.json) |
| Late messages ignored after losing the old socket | [56](returns/prior/summary.json) | [58](returns/current/summary.json) |

At 1280 × 800 the old canvas jumped from 1176 × 504 to 1176 × 554. The weapon image scale went from 512 to 720 and back. On the current player it stayed at 512 with a 504-pixel canvas height. We compared the first painted surface with an independent render. The outgoing weapon owns the final shot, tracer and impact even if the next weapon is already visible. In four games with the tab visible, all 32 shots on each build had the correct origin and cues on both clients. One preliminary run under load missed the first paint before the tracer expired. The recorded runs require every trace. Repeat under load at freeze.

In two games per build we restored visibility before releasing buffered messages. In two more, delivery happened while hidden. Held keys and repeats produced no extra shots. On the new player the two visible returns delayed 22 and 24 messages by 1,072 and 1,145 ms respectively. In a separate Yerevan test the opponent fired once while the tab was hidden and again after it was visible. We delivered both shots in order at the same time. The current browser played only the second cue. A third live shot sounded normally. The first test listener ran too late to pause the game. The recorded test installs it before joining.

## Further checks

* [Normal play](normal/current/summary.json) and the [earlier run](normal/prior/summary.json) each covered four matches, 40 shots, eight promotions, eight respawns and 24 first frames. [Touch](fingers/current/summary.json) and the [earlier touch sample](fingers/prior/summary.json) covered both teams with Fire held through two promotions. At 640 × 320 the emulated browser lost focus while reporting the page visible. We checked actual tab visibility separately on desktop.
* Four interrupted seat returns per build preserved the correct weapon, scores and ammunition. The other player saw all eight shots per room. The returning player never heard the two missed shots. Fresh AK-47 fire and reload left 12 loaded and 23 in reserve.
* [24 maps](worlds.json) on both teams covered 384 starts, 2,368 bot visits, 3,072 races and 2,211,840 visibility samples. There were no exposed starts. The six prior chase contacts remain. [Movement](movement.json) matched 7,680 trajectories and 80 corner cases. The [two ZIPs](pair.json) passed independent tests, [identical rebuilds](reproduced.json) and [rollback](recovery.json). Only three web source files and their compressed copies [changed](comparison.json).
* All five modes including [Gun Game](modes/gun-game/summary.json), [17 firearm rooms](rooms.json), 1,332 shots, 102 reloads, [68 returns](handoff.json), [16 competing returns](current/wss.json) and two simultaneous 8v8 rooms on both [player](twoplayer.json) and [internal server](twoserver.json) passed locally. The input order and corner checks replay full-room action delivery. [Audio](audio/summary.json) retained the saved choices. Footsteps and ambient audio stayed off by default.

| Package | SHA-256 |
|---|---|
| [Local player](player.json) | `543bade24b07b5f1a9a2f66f5f83946971c5bf50507feb7d998ee5f69a299e69` |
| [Internal server](internal-server.json) | `4a21cfa6aa79f51a7cf554f6624f30cf6630d570dc926b2a22495704a67fa505` |

The tests used isolated accounts, local sockets and browser audio events. Physical phones and speakers, Linux, external WSS, distribution rights, the founder's hosting and production mail remain open. No public deployment.

## Reproduce

From a full checkout with Python 3.10 or newer, run the offline checks first. Add the port to check the listening game, 67 client files and map revisions. Live runs require .NET 10, Chrome, Playwright, psutil and websockets 15. Use a clean extraction and new output paths. For the earlier player, use the stillaim receipt and append `--reference` to the effects, tabs and sound commands.

```powershell
python -I -S -B game/qa/shiftfire_check.py
python -I -S -B game/qa/shiftfire_check.py --port 5081
python -I -S -B game/qa/shiftfire_check.py --port 5080
$game = ".local-check/shiftfire/player"
$receipt = "game/verification/arda-worlds/shiftfire/player.json"
$out = ".local-check/shiftfire-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/coldframe_ladder.py $game $receipt "$out/normal"
python -B game/qa/shiftfire_effects.py $game $receipt "$out/effects"
python -B game/qa/shiftfire_tabs.py $game $receipt "$out/desktop"
python -B game/qa/shiftfire_touch.py $game $receipt "$out/fingers"
python -B game/qa/shiftfire_return.py $game $receipt "$out/returns"
python -B game/qa/shiftfire_sizes.py $game $receipt "$out/size.json"
python -B game/qa/shiftfire_sound.py $game $receipt "$out/burst.json"
```
