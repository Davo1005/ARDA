# ARDA · AK-47 and delayed magazine feedback

December 22, Yerevan · [Compare the models and play frames](index.html) · [Game 165bee1ceda5](https://github.com/Davo1005/ARDA/commit/165bee1ceda50acd537d8c7cf4f780adf42c00d3) · [Previous game](../lastshot/README.md)

## AK-47

The [model](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/ak-47.js) has a curved dark steel cover, raised bands and a narrow worn edge. A deeper walnut color replaces the orange cast on the stock and handguard. This is original geometry rendered by ARDA. The first-person views use the game's held sprite, the side views use its shop renderer and the Depot frames come from two separate Gun Game runs. The positions and shot timings differ slightly between games. Only the AK-47 model changed.

The base mesh went from 1,398 faces to 1,583. The grip point, muzzle location and 228 magazine faces stayed consistent across the standard model and ten finishes. Each build had 44 distinct hand images across the two teams and two render sizes. All 44 matched between the worker and synchronous renderer, pixel for pixel. In a separate check, all 24 sampled reload frames for the standard model matched the full reference render. See [before](art/prior/summary.json) and [after](art/current/summary.json). The four retained reload PNGs show the last view, Amber at 720. The measurements cover both teams and both sizes.

## The last cartridge

The [client](../../../work/full-game/PrismYard.Server/wwwroot/client.js) used to skip an old shot when the player returned to a tab, but an empty trigger has its own sequence number. The missed update made the weapon tilt as though the player had just pressed Fire. When the page is hidden or the existing return filter considers an event too old, the client now advances the hand state for either counter. The age window is an estimate of 500 ms around tab return. Browser timing and network jitter can affect the boundary. The server still owns ammunition, reloads and fire timing.

| Two-team M4A4 test | [Previous](magazine/prior/dry/summary.json) | [Current](magazine/current/dry/summary.json) |
|---|---:|---:|
| Shots across three magazines each | 72 | 72 |
| Manual reloads | 4 | 4 |
| Delay for the two empty presses | 1,225 / 1,171 ms | 1,261 / 1,672 ms |
| Unwanted tilts on tab return | 2 | 0 |
| Tilts from fresh presses | 2 | 2 |

* In [Yerevan](magazine/current/tabs/summary.json), the clients took turns receiving an older shot and a newer one in a single batch after a tab switch. The first was 1,262 or 1,229 ms old, the next only 9 or 25 ms. The observer drew and sounded shots two and three only. The shooter got recoil on all six shots. The probe counts submitted tracer geometry. Cover can hide a tracer from the observer.
* [Touch emulation](magazine/current/touch/summary.json) held updates during the final cartridge, an empty press and the next shot at 640 × 320. Both automatic reloads completed. Across 26 shots there were 52 traces on the two views and zero unintended shots.
* [Two interrupted reloads](magazine/current/reload/summary.json) at Depot returned the players to the same seats. After fresh manual reloads the two clients agreed on 11 of 12 loaded after each new shot. The old connection added no shots.
* [Gun Game](ending/current/return/summary.json) passed eight reconnects and replays with 72 old events ignored. The two [reward checks](ending/current/reward/summary.json) kept 50 XP each after fresh sign-in. All 64 [promotion traces](effects/current/summary.json) appeared. Keep the earlier missed first frame under load on the freeze checklist.

## Release checks

Both [packages](comparison.json) [rebuilt identically](reproduced.json) and [rollback](recovery.json) used isolated data. Web file changes were limited to the AK-47, client and their compressed copies. No rules, maps, server source or sound preferences changed. Ambient audio and footsteps remain opt-in.

| ZIP | SHA-256 |
|---|---|
| [Player](player.json) | `7c7eb99b81a4f8a823d1f1f07d964796c9204d7edd8f57832b9acdfae31d72f6` |
| [Internal server](internal-server.json) | `fc1467bedb3f540e8283bdcc427871cfb658e60dda16b76ef5f8c05b2dc83658` |

Both teams passed the [24-map check](worlds.json) with 384 starting seats, 2,211,840 visibility samples, 150 cover checks, 384 bot pursuits and 2,368 visits. No exposed spawns or contacts on fixed visits. Retain the six-contact pursuit baseline. [Movement](movement.json) matched 7,680 trajectories and 80 corner tests. [17 private firearm rooms](rooms.json) completed 1,332 shots and 102 reloads. Also checked [68 seat returns](handoff.json), [16 WSS races](current/wss.json) with zero stale shots, local [TLS 5v5 and 8v8](wss.json) and two concurrent 8v8 rooms on each of the [player](twoplayer.json) and [internal](twoserver.json) packages.

One [Harbor camera run](camera-sampling.json) during overlapping browser tests failed the strict trace comparison. Amber recorded 24 samples and the other client 25. Only the peer recorded 14,664 ms. Both reported the same fixed position, aim and feedback for the whole interval. Three fresh runs passed the unchanged check, including [this one](camera/summary.json) and two running concurrently. The missing sample remains unexplained. Repeat under load at freeze. Early test setup also required sending R through the browser input API.

These checks used local Windows, Chrome and Web Audio. They leave physical phones and speakers, native Linux, external clients and WSS, public distribution rights, founder hosting details and production email outstanding. No public deployment.

## Repeat

Use Python 3.10 or newer in a full checkout. The two port checks require a running local game. Browser captures use a clean extracted player ZIP, .NET 10, Chrome, Playwright, psutil and websockets 15. Use fresh output paths. To reproduce the earlier results, substitute the [previous receipt](../lastshot/player.json) and its matching game, then add `--reference` to the dry test only.

```powershell
python -I -S -B game/qa/mixedfire_check.py
python -I -S -B game/qa/mixedfire_check.py --port 5081
python -I -S -B game/qa/mixedfire_check.py --port 5080
$game = ".local-check/mixedfire/player"
$receipt = "game/verification/arda-worlds/mixedfire/player.json"
$out = ".local-check/mixedfire-repeat"
New-Item -ItemType Directory -Path $out
foreach ($case in "art","dry","tabs","touch","reload") {
    python -B "game/qa/mixedfire_$case.py" $game $receipt "$out/$case"
    if ($LASTEXITCODE) { throw "Failed $case" }
}
```
