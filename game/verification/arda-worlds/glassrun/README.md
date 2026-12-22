# ARDA · AWP and scope controls

December 22, Yerevan · [Compare the game frames](index.html) · [Game 49f80679db25](https://github.com/Davo1005/ARDA/commit/49f80679db2501881589623b16d8251e50a8dd50) · [Previous build](../marchline/README.md)

## What players see

[The new AWP](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/awp.js) has an olive thumbhole stock, a rounded cheek rest, darker steel, fluting around the eyepiece and a layered lens with a fine brass ring. The base mesh grew from 1,371 to 1,760 faces. The [reload animation](../../../work/full-game/PrismYard.Server/wwwroot/long-emitter-view.js) now moves the magazine with the player's hand during the existing 1.78 second reload. The server still decides when the ammunition changes.

| View | [Previous](scope/prior/art/summary.json) | [Current](scope/current/art/summary.json) |
|---|---|---|
| Side | [Olive finish](scope/prior/art/profile-0.webp) | [Olive finish](scope/current/art/profile-0.webp) |
| First person | [Cyan](scope/prior/art/cyan.webp) · [Amber](scope/prior/art/amber.webp) | [Cyan](scope/current/art/cyan.webp) · [Amber](scope/current/art/amber.webp) |
| Yerevan station | [In play](scope/prior/mouse/cyan-ready.webp) | [In play](scope/current/mouse/cyan-ready.webp) |
| Delayed input | [Obsolete 3× hint](scope/prior/touch/amber-fire-gap-status.png) | [Connection warning](scope/current/touch/amber-fire-gap-status.png) |

All 11 finishes retained their grip and muzzle coordinates. The synchronous and worker renders matched on 44 hand views per version. The current model has 24 magazine faces. All 24 reload samples at two sizes on both teams matched full reference renders pixel for pixel. [AK-47](art/current/summary.json) and [M4A4](carbine/current/summary.json) still matched their earlier renders.

## Controls before and after

The [client](../../../work/full-game/PrismYard.Server/wwwroot/client.js) releases aim when updates go stale. The scope was already off, but the frame skipped the status update, leaving the 3× hint on screen. The same delay could leave a normal firearm marked Ready. The stale transition now sets the warning once. Fresh updates restore the weapon status.

The [action row](../../../work/full-game/PrismYard.Server/wwwroot/yard.css) takes space for 3× from the reload control. Fire and Team Beacon now stay put. Each layout trial switches from M4A4 to AWP, aims, switches to the knife and returns to M4A4. Cyan uses the mouse and Amber uses emulated touch in this test. Both teams use each input method separately in the delay tests.

| Measure | Previous | Current |
|---|---:|---:|
| Layout trials with displaced buttons | [8 of 16](scope/prior/sizes/summary.json) | [0 of 16](scope/current/sizes/summary.json) |
| Layout trials with resized view | 1 of 16 | 0 of 16 |
| Stale mouse hints | [2](scope/prior/mouse/summary.json) | [0](scope/current/mouse/summary.json) |
| Stale touch hints | [4](scope/prior/touch/summary.json) | [0](scope/current/touch/summary.json) |

Chrome exercised 48 weapon changes over eight viewport sizes. The delayed mouse sequence included six pointer locks, four tab switches and four shots. The touch sequence included four swipes, four switches and six shots. We saw no extra shots or stale actions. The [AK-47 moving reloads](swaps/current/pace/summary.json) covered 4.058 and 4.156 game units while crouched. [Observer frames](swaps/current/peer/summary.json) showed no late cues or old traces. The [M4A4 reload](magazine/current/reload/summary.json) and [touch](magazine/current/touch/summary.json) tests now require the connection warning on this build. They still check the earlier hint on the three earlier builds.

## Melbourne braking and load

A previous loaded 8v8 trial missed a required knife brake contact. The [diagnostic](../../../qa/glassrun_brake.py) records outgoing controls and positions in separate local WSS rooms. Cyan seat 6 needs an estimated 212 ms of effective sprint from rest for this path. The [previous](scope/prior/brake.json) and [current](scope/current/brake.json) packages each ran six trials per condition.

| First input | Previous contacts | Current contacts | Current send interval |
|---|---:|---:|---:|
| Normal | 6 | 6 | 229–257 ms |
| First write delayed 55 ms | 1 | 0 | 152–198 ms |
| Same delay, hold at least 240 ms | 6 | 6 | 241–248 ms |

The delayed starts on this package stopped 0.086 to 0.489 units short. This supports a timing explanation. The original failed run lacks position records, so its exact cause is unknown. Game physics and the original contact check are unchanged. The [first](hold1.json) and [second](hold2.json) hold tests and both leave tests passed. All 64 contact cases reached cover. The 1,727 measured intervals peaked at 83 ms with no realignments.

The first 320 px retry test failed its combined duplicate tap assertion during high CPU load. The original test passed on repeat. Three more paired trials with click timestamps recorded 105–108 ms between taps, counts 1 then 2, zero duplicate opens and [one successful distinct retry](retry.json) per seat. The first failure has no timestamp trace. Repeat this gesture under load at freeze. Preserve the original deadlines.

## Local packages

The [24 maps](worlds.json) retained their revisions, with zero exposed starts, 150 cover cases, 384 pursuits, 2,368 visits, 2,211,840 sight samples and the existing six pursuit contacts. [7,680 trajectories and 80 corner checks](movement.json) retained their previous results. [17 firearm rooms](rooms.json) completed 1,332 shots and 102 reloads. Checked [68 seat returns](handoff.json), [16 races](current/wss.json), [local 5v5 and 8v8](wss.json) and two concurrent 8v8 rooms on each [player](twoplayer.json) and [internal](twoserver.json) build. [Audio choices](audio/summary.json) persisted and footsteps and background audio stayed opt-in.

The [comparison](comparison.json) limits web changes to four files and their compressed copies. [Both builds reproduced](reproduced.json). [Rollback](recovery.json) used isolated data and ten profiles.

| ZIP | SHA-256 |
|---|---|
| [Local player](player.json) | `6ace6e56afa505f9c68d56ec15452900927ee569f78a3c4c23deef5ddefde5b1` |
| [Internal server](internal-server.json) | `485c1f07d2cb06700c12821793ee9de5c554445c50cf10f488b86b15a9232c5e` |

These are local checks. Before public release, confirm hosting, URL, mail delivery, asset rights and external WSS clients. Native Linux and physical low-memory phone checks remain open. Follow the [December 23 freeze and December 24 release plan](../../../../tasks/engineering/release-dec24.md).

## Repeat

Use a full checkout with Python 3.10 or later. Browser captures use an extracted package, .NET 10, Chrome, Playwright, psutil and websockets 15. Choose a fresh output folder. To compare the [previous build](../marchline/player.json), use its matching extraction, receipt and internal archive, change the brake checkpoint to marchline and add `--reference` to the sizes command only.

```powershell
python -I -S -B game/qa/glassrun_check.py
python -I -S -B game/qa/glassrun_check.py --port 5081
python -I -S -B game/qa/glassrun_check.py --port 5080
$game = ".local-check/glassrun/player"
$receipt = "game/verification/arda-worlds/glassrun/player.json"
$out = ".local-check/glassrun-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/mixedfire_art.py $game $receipt "$out/art" --awp
python -B game/qa/glassrun_sizes.py $game $receipt "$out/sizes"
python -B game/qa/glassrun_mouse.py $game $receipt "$out/mouse"
python -B game/qa/glassrun_touch.py $game $receipt "$out/touch"
python -B game/qa/glassrun_brake.py ".local-check/glassrun/boxed/internal-server" "$out/brake.json" --checkpoint glassrun
```
