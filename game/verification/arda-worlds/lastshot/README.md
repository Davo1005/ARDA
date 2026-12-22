# ARDA · Last shot and replay

December 22 in Yerevan · [View the comparison](index.html) · [Game ffaa6249d136](https://github.com/Davo1005/ARDA/commit/ffaa6249d13665f2de6cb28a7a40541199222574) · [Previous build](../shiftfire/README.md)

Firing an M4A4 and immediately switching tabs could leave the browser waiting for the reply. If it arrived after the tab became visible, the old shot still produced fresh recoil and a tracer. The previous sound fix had already silenced this event. We reproduced the visual problem on both teams at Yerevan station.

The [client](../../../work/full-game/PrismYard.Server/wwwroot/client.js) now uses the same estimated 500 ms cutoff for late gun effects as for sound. It also handles updates received while the page is hidden. The [hand](../../../work/full-game/PrismYard.Server/wwwroot/loadout-view.js) and [shot effects](../../../work/full-game/PrismYard.Server/wwwroot/long-emitter-feedback.js) keep the accepted shot number without triggering another animation. The next live shot still has recoil, sound and a tracer. The cutoff uses server timestamps and elapsed browser time. Jitter near the boundary can affect which events qualify. No model, weapon stats, server logic, audio preferences or map changed.

## What the two players saw

| Test | [Before](ending/prior/motion/summary.json) | [After](ending/current/motion/summary.json) |
|---|---:|---:|
| Buffered first shot, Cyan | 1,282 ms | 1,295 ms |
| Buffered first shot, Amber | 1,315 ms | 1,335 ms |
| Late recoil events across both teams | 2 | 0 |
| Late tracer events | 2 | 0 |
| Late gun sounds | 0 | 0 |
| Fresh shots with recoil, sound and tracer | 2 | 2 |

In both runs the magazine went from 12 to 11 after the delayed shot. Both sockets agreed on 10 loaded and 24 in reserve after the next shot. The probe held original incoming states on loopback and switched real Chrome tabs. The two builds ran separately. The [earlier mixed burst test](burst-current.json) also passed with only shot two sounding on delivery and shot three sounding live.

## Gun Game at Depot

The winner progressed from M4A4 to Five-SeveN to AK-47. These checks passed before and after the fix.

* [Desktop](ending/current/tabs/summary.json) · [Previous](ending/prior/tabs/summary.json). Both shooters held Fire through the winning shot. We delayed the final states by 2,318 and 1,918 ms. Each tab switch stopped an active beacon sound. The connected opponent heard the last shot and hit once. The returning winner saw 3–0 and 9/24 without a late sound. Repeats and release never restarted play. A new press started one match with 0–0 and 12/24. The first shot left 11/24. The shot counter continues across matches.
* [Touch](ending/current/touch/summary.json) · [Previous](ending/prior/touch/summary.json). Chrome emulated 640 × 320 with real browser touch events. The tab lost focus but stayed visible. Releasing Fire 452 and 543 ms after delivery caused no new action. The test checked 2,501 frames.
* [Account rewards](ending/current/reward/summary.json) · [Previous](ending/prior/reward/summary.json). The losing player received the results 2,162 and 1,970 ms late in consecutive games. Two replay requests per finish started a single new match. Each verified player earned 25 season XP per completed match. Both still had 50 after page reload and a fresh login.
* [Eight disconnections](ending/current/return/summary.json) · [Previous](ending/prior/return/summary.json). We removed the winner or loser from each team before the client saw the finish. The opponent either waited or chose Play again during the absence. All seats returned with renewed credentials. After the new match began, all 71 final states from closed sockets were ignored. The first painted hands matched independent renders. All 5,534 sampled active frames used the expected weapon.

## Release checks

The [24 maps](worlds.json) kept the same two-team visibility, speed, routes, 150 cover checks, 384 bot pursuits and 2,368 visits. The four contact samples in this run match the previous package. Keep the wider six-contact baseline in the city queue. [Movement](movement.json) preserved 7,680 trajectories and 80 corner checks. The [17 private firearm rooms](rooms.json) passed 1,332 shots, 102 reloads and 68 stale command checks. There were [68 authenticated seat returns](handoff.json) and [16 private WSS races](current/wss.json) with no stale shots. The [TLS test](wss.json) filled 5v5 and 8v8. Both the [player](twoplayer.json) and [internal server](twoserver.json) handled two simultaneous local 8v8 rooms each.

The [promotion test](effects/current/summary.json) observed all 64 expected traces under concurrent load with no view jumps. Keep the earlier missed first paint on the freeze checklist. During overlapping test runs several disposable registration or navigation attempts timed out before play. Fresh runs passed with the original timeouts. A Harbor test sampled the second packet from the passive socket recorder against a HUD still showing the first. Its test now samples the state processed by the client. The raw packets remain separate. The [repeat](camera/summary.json) measured zero post-return drift. Another test needed its output folder created before writing. No game behavior changed for these test issues.

Both archives [rebuilt identically](reproduced.json). [Rollback](recovery.json) used isolated data. [Package comparison](comparison.json) limits the web changes to three JavaScript files and their compressed copies. Player SHA-256 is `632fc4df6f03bc902c47ab08688fb99fcca6f427972b5d8e7756b40e117847ef`. Internal server SHA-256 is `0522a8fbda2f5b7e488b55c7d6629c488e53dcd6a101ca617351df49d88398b4`.

This was local Chrome and Web Audio testing. Physical phones, speakers, native Linux, independent external WSS, public asset permissions, founder hosting and production email still require separate checks. No public deployment.

## Reproduce

Use Python 3.10 or newer and a full checkout for the offline check. The port checks expect the game to be running locally. Chrome runs require the extracted, clean [player](player.json), .NET 10, Playwright, psutil and websockets 15. Use new output directories. To compare an older build, supply the [previous receipt](../shiftfire/player.json) and its matching extraction. Append `--reference` only to the motion test.

```powershell
python -I -S -B game/qa/lastshot_check.py
python -I -S -B game/qa/lastshot_check.py --port 5081
python -I -S -B game/qa/lastshot_check.py --port 5080
$game = ".local-check/lastshot/player"
$receipt = "game/verification/arda-worlds/lastshot/player.json"
$out = ".local-check/lastshot-repeat"
New-Item -ItemType Directory -Path $out
foreach ($case in "motion","tabs","touch","return","reward") {
    python -B "game/qa/lastshot_$case.py" $game $receipt "$out/$case"
    if ($LASTEXITCODE) { throw "Failed $case" }
}
```
