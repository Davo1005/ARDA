# ARDA · AUG and AWP reloads

December 22, Yerevan · [Compare the game frames](index.html) · [Game a31ef522edcc](https://github.com/Davo1005/ARDA/commit/a31ef522edcc3dce70f9e5b118ad591fdccd3930) · [Previous build](../glassrun/README.md)

## What changed

The [AUG model](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/aug.js) has a deeper olive finish, reshaped stock, curved guard, cast metal rail, ribbed eyepiece and layered lens. The base model grew from 1,374 to 1,757 faces. The left hand now moves back to the magazine behind the grip and returns to the front handle. The existing 14-round capacity, 1.32 second reload and firing cadence are unchanged.

| View | Previous | Current |
|---|---|---|
| AUG profile | [Side](reload/prior/art/profile-0.webp) | [Side](reload/current/art/profile-0.webp) |
| AUG in hand | [Cyan](reload/prior/art/cyan.webp) · [Amber](reload/prior/art/amber.webp) | [Cyan](reload/current/art/cyan.webp) · [Amber](reload/current/art/amber.webp) |
| At Yerevan station | [Held](reload/prior/aug/cyan-held.webp) · [Reloading](reload/prior/aug/cyan-out.webp) | [Held](reload/current/aug/cyan-held.webp) · [Reloading](reload/current/aug/cyan-out.webp) |
| AWP interrupted reload | [Magazine](reload/prior/peer/amber-reload.webp) · [Knife](reload/prior/peer/amber-knife.webp) | [Magazine](reload/current/peer/amber-reload.webp) · [Knife](reload/current/peer/amber-knife.webp) |

Across [11 AUG finishes](reload/current/art/summary.json), both hand renderers agreed on 44 views. The grip and muzzle positions stayed fixed. All 24 sampled reload composites matched the reference. In [two live rooms](reload/current/aug/summary.json), 120 of 247 recorded frames used separate glove, receiver and magazine layers. The magazine edge is subtle at 1087 × 537. The glove and the edge of the screen obscure most of it. A larger trial lift exposed the bottom of a layer while sprinting. The shipped pose passed [1,560 edge checks](actions.json) for both guns and teams at two sizes while walking, crouching and sprinting.

## An old press started a new reload

The [prior touch test](reload/prior/touch/summary.json) reproduced three unintended actions on each team. In one case, a second finger rested on the disabled Reload button through a magazine change. Firing made Reload available again, and lifting that finger sent an extra command. In another, a different finger had already activated Reload. A primary touch on a full magazine could also trigger a reload after firing with Space.

The [gesture handler](../../../work/full-game/PrismYard.Server/wwwroot/movement-stance.js) checks the button at press time. The [client](../../../work/full-game/PrismYard.Server/wwwroot/client.js) cancels pending reload presses when it sends the command or disables reload. A pending scope action stays independent. Mouse presses, keyboard activation and the delayed fallback for a missing native click have separate checks.

The [new test](reload/current/touch/summary.json) recorded zero unintended commands in six releases. Both peers agreed on 12 shots, two interrupted reloads and ten completions. A fresh AWP reload after switching back from the knife transferred one round from reserve. [Two delayed observers](reload/current/peer/summary.json) received the old shot after 2,531 and 2,557 ms. Neither replayed a stale cue or trace. Both saw the next live shot.

## Background rendering

The first [AWP worker request](reload/prior/worker.json) used to return an empty result because slot 27 was missing. The fallback rendered the right image on the main thread but stopped the worker, dropping the queued replacement. The [reload worker](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/reload-worker.js) now loads the base and painted AWP and AUG models. The [queue test](reload/current/worker.json) received the AWP and the latest pending AK-47, skipping the superseded M4A4. All 264 layer images matched direct rendering for both guns, 11 finishes, two teams and two resolutions. The earlier AWP fallback pixels matched the new worker pixels.

## Release checks and open observations

* [All 24 worlds](worlds.json) retained their authored revisions. Both teams covered 384 starts, 2,368 bot visits, 384 pursuits, 150 cover cases and 2,211,840 sight samples. Zero starts were exposed. The six pursuit contacts remain the baseline. [7,680 trajectories and 80 corners](movement.json) matched earlier results.
* [17 private rooms](rooms.json) completed 1,332 shots and 102 reloads. Also checked [68 seat returns](handoff.json), [local TLS 5v5 and 8v8](wss.json), [16 reconnect races](current/wss.json), simultaneous 8v8 rooms on the [player](twoplayer.json) and [internal](twoserver.json) builds, all five modes and [saved sound choices](audio/summary.json). Background sound and footsteps remain off by default.
* [Eight narrow returns](reload/current/retry/summary.json) each opened one socket after a controlled 503. Chrome grouped the two quick taps at 167.1 and 124.1 ms. The slower taps were separate attempts. The cause of the earlier untraced duplicate tap failure remains open.
* All 64 cover tests reached contact. During concurrent tests, 20 of 1,693 intervals reached 100 ms, peaking at 158 ms. There were 83 unmatched recipient samples across [leave 1](leave1.json), [hold 1](hold1.json), [hold 2](hold2.json) and [leave 2](leave2.json). The lighter [leave repeat](leave-repeat.json) and [hold repeat](hold-repeat.json) matched 892 frames, with zero unmatched samples and a peak of 71 ms. A separate [ordered delivery test](orders-3.json) reached 194 ms. Repeat under controlled load during freeze.
* The initial movement replay missed the 340 ms hold minimum during parallel testing. The probe now waits for the browser to receive the trusted repeat or touch move before starting its 350 ms hold. The [eight repeats](reset/drive/summary.json) passed with the original assertion. Several simultaneous Chrome tests encountered temporary file locks or startup timeouts and one AUG run undersampled peak travel. Smaller batches passed the original travel checks. Windows Chrome touch emulation, loopback networking and a second checkout on this machine do not establish physical device or external network performance.

## Local packages

The [file comparison](comparison.json) limits web changes to six modules and their compressed copies. [Both ZIPs rebuilt identically](reproduced.json). [Rollback](recovery.json) used isolated profiles.

| Package | SHA-256 |
|---|---|
| [Local player](player.json) | `d24e91bb00ea0dda6b55cc1d3e0bafedf40d3addb09017413b38048bef0fcdde` |
| [Internal server](internal-server.json) | `058d772a6d90e302eae05fb6be1077311f0b44a1374f1ad066f3d13385325db4` |

Public delivery awaits founder-provided hosting, address, mail service and access, distribution clearance and independent external WSS testing. Native Linux, physical phones and speaker checks remain open. Follow the [December 23 freeze and December 24 release plan](../../../../tasks/engineering/release-dec24.md).

## Repeat

Use Python 3.10 or later in a full checkout. The evidence verifier runs offline. Live capture uses a clean extraction, .NET 10, Chrome, Playwright, psutil and websockets 15. Choose a fresh output path.

```powershell
python -I -S -B game/qa/lockstep_check.py
python -I -S -B game/qa/lockstep_check.py --port 5081
python -I -S -B game/qa/lockstep_check.py --port 5080
$game = ".local-check/lockstep/player"
$receipt = "game/verification/arda-worlds/lockstep/player.json"
$out = ".local-check/lockstep-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/mixedfire_art.py $game $receipt "$out/aug-art" --aug
python -B game/qa/mixedfire_art.py $game $receipt "$out/awp-art" --awp
python -B game/qa/lockstep_worker.py $game $receipt "$out/awp-art/summary.json" "$out/aug-art/summary.json" "$out/worker.json"
python -B game/qa/lockstep_inputs.py $game $receipt "$out/actions.json"
foreach ($case in "aug","peer","touch","retry") {
    python -B "game/qa/lockstep_$case.py" $game $receipt "$out/$case"
    if ($LASTEXITCODE) { throw "Failed $case" }
}
```
