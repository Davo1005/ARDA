# ARDA · MP5-SD and the first frame in a room

December 22, Yerevan · [Compare the two models and opening shots](index.html) · [Runtime 07f96022763a](https://github.com/Davo1005/ARDA/commit/07f96022763a20d69c7c50718adfe0cff4a9165f) · [Previous build](../drawclock/README.md)

## MP5-SD

The [new mesh](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/mp5-sd.js) has a rounded shoulder pad with raised rubber ribs, a fluted sight drum with an open aperture, a collar that breaks up the reflection along the suppressor and a folded magazine lip. The base mesh grew from 1,393 to 1,645 faces. All 98 magazine faces move with the support hand during reload. The grip, muzzle, skin IDs and ammo rules stayed fixed.

| View | Before | After |
|---|---|---|
| Profile | [Base](entry/prior/art/profile-0.webp) | [Base](entry/current/art/profile-0.webp) |
| Held view | [Cyan](entry/prior/art/cyan.webp) · [Amber](entry/prior/art/amber.webp) | [Cyan](entry/current/art/cyan.webp) · [Amber](entry/current/art/amber.webp) |
| Reload | [Amber](entry/prior/touch/amber-reload.webp) | [Amber](entry/current/touch/amber-reload.webp) |
| After firing | [Cyan](entry/prior/touch/cyan-fire-3.webp) | [Cyan](entry/current/touch/cyan-fire-3.webp) |

The [art check](entry/current/art/summary.json) covers 11 looks, 44 rendered hands and 24 reload samples. The [worker check](reload/current/worker.json) matched all 660 reload layers across AWP, AUG, FAMAS, Galil AR and MP5-SD. [3,900 frames](actions.json) had no visible cuts, including 3,420 with separated reload layers.

In [two touch rooms](entry/current/touch/summary.json), players fired as soon as they entered play, switched to the MP5-SD and turned the emulated phone upright and back. Both let go during delayed delivery. The tests recorded six shots and 12 traces across both seats, two explicit reloads and no unrequested shot. Each player finished with 17 loaded and 35 in reserve.

## Why a ready hand could be slow

The lobby can finish rendering the starter or the returning player's gun before the first game frame. The waiting and playing states used to cancel that worker even if it had the exact requested image queued for delivery. [HeldDeviceView](../../../work/full-game/PrismYard.Server/wwwroot/loadout-view.js) now retains the first pending request only when its slot, team, skin and scale still match the head of the new queue. It replaces the rest with the current mode's equipment. A synchronous first draw still wins if delivery is late.

The [previous](entry/prior/pending.json) and [current](entry/current/pending.json) probes hold one real worker reply at the event boundary. They check both teams at 512 and 720. All 24 first hands per build matched a separate render. A late reply never replaced the displayed hand. A changed team, size or paint rejected the old result.

| Matching requests | Ready pictures used | Median processing | Mean processing |
|---|---:|---:|---:|
| Previous | 0 of 8 | 65.25 ms | 65.54 ms |
| Current | 8 of 8 | 5.45 ms | 5.49 ms |

These are eight controlled cases per build. Times cover delivery and hand assembly during the state transition. They exclude network travel, earlier worker computation, map startup and display scanout. Background load differed.

## Yerevan startup

[Previous opening](entry/prior/start/summary.json) · [Loaded opening](entry/current/start/summary.json) · [Previous scene profile](entry/prior/profile/summary.json) · [Current scene profile](entry/current/profile/summary.json)

Two players joined with Chrome's cache disabled, 2× CPU slowdown and a 2 GB memory hint. Cold mode held worker submissions until both hands appeared. Prepared mode waited for real images. Blocked mode denied equipment workers. Each player fired the M4A4, switched to the AWP and fired again during startup. All 12 shots in each run had the right hand, ammo and trace. In the loaded current run the map was ready after 2.07–3.99 seconds. Preparing a fresh AWP took 49.5–60.5 ms with a ready image and 334.3–381.7 ms with the worker blocked.

A second pair of runs measured the renderer in more detail. The current run spent 1,376–1,828 ms between entering setScene and the first static buffer upload. Submitting the sunlight pass took 7–12 ms. These timings measure main-thread work and submission, excluding completion on the GPU. The scene preparation interval includes geometry, surface lighting and camera batches. Split those three before changing the renderer. The runs overlapped other tests and cannot establish a change in overall map speed.

The [separate current run](entry/quiet/start/summary.json) started after the concurrent browser suites ended. Join to map readiness took 1.23–1.76 seconds. Input to the first visible M4A4 trace took 28.0–38.5 ms. In these six runs the pre-upload phase took 633–731 ms. From the first static upload call to the start of the sunlight pass, two prepared cases took 13–18 ms while four cold or blocked cases took 364–455 ms. Recheck the latter interval separately. It includes driver work and other calls between markers.

## Melbourne and overload

[Earlier measurements](entry/prior/order/summary.json) · [New measurements](entry/current/order/summary.json)

Four isolated and nine overlapping 5v5 rooms used authenticated loopback WSS. Each build delivered all 2,080 ordered events and all 234 observer receipts for 26 opening shots. At 99.4–100% host CPU the current build had 14 missing intermediate timer samples across clients relative to the union. The largest server timestamp gap was 101 ms isolated and 151 ms concurrent. The previous 285 ms gap did not recur. The measurements cannot rule out a pause common to all listeners.

The [first 8v8 braking test](brake-loaded.json) missed one required contact in six normal runs. Run 4 ended 188,875 micrometres short. A 228.646 ms client hold produced travel consistent with about 192.386 ms of simulated acceleration. The runner stayed outside the wall. All six minimum-hold controls reached it. The verifier keeps the original strict failure and checks its trajectory separately. The [strict repeat](scope/current/brake.json) passed six of six normal and six of six minimum-hold runs. The six deliberately delayed runs stopped short as allowed by that control.

[A separate 13-room repeat](entry/quiet/order/summary.json) used 7.2–16.3% host CPU. The maximum server gap was 65 ms in both groups with zero missing timer labels. The heavier run remains part of the check.

Four browser captures also required a retry under contention. The initial MP5-SD test triggered 637 ms after receipt, past the 500 ms sampling window, with the tap accepted. The first Galil transition missed its 500 ms window. The initial FAMAS sequence timed out waiting for an amber knife update. An AUG snapshot missed an exact alignment guard. The unchanged tests passed on retry. These observations remain on the freeze checklist. In the final [timed selection run](timing/current/swap/summary.json) all 64 first frames were correct, and four-selection bursts took 203–476 ms.

## Release checks

* [All 24 worlds](worlds.json) ran on both teams with eight seats per side. Of 2,211,840 moving sight samples, 596,772 were visible. No spawn seats were exposed. No fixed visit hit a wall. Six earlier pursuit contacts remain. [Movement](movement.json) matched 7,680 trajectories and 80 corner cases.
* [17 firearm rooms](rooms.json) exercised 1,332 shots and 102 reloads, including 34 cancellations. [68 authenticated returns](handoff.json), [local HTTPS and WSS](wss.json), two concurrent 8v8 rooms on each of the [player](twoplayer.json) and [internal server](twoserver.json) packages, and all five modes passed.
* The three [ordered delivery checks](orders-3.json) peaked at 105, 108 and 82 ms between adjacent server timestamps. All 1,664 ordered deliveries per run matched. The [repeat](orders-repeat.json) peaked at 65 ms. These intervals include simulation and delivery scheduling. The 64 cover runs saw 64 contacts with a peak server interval of 123 ms. The first [hold series](hold1.json) recorded 16 unmatched samples across two Melbourne rooms. The other three series had zero.
* Both teams retested sprint, crouch, knife travel, scoped fire, Gun Game, replay, rewards, reconnection and [audio choices](audio/summary.json). Ambience and footsteps stay silent until selected.

## Local packages

The [file comparison](comparison.json) limits web changes to two modules and their compressed copies. [Both ZIPs rebuilt identically](reproduced.json). [Rollback](recovery.json) used isolated profiles.

| Package | SHA-256 |
|---|---|
| [Local player](player.json) | `e092693453dea27ebb9dfce123a71ee1298702da6e951254c464ae8966a354b5` |
| [Internal server](internal-server.json) | `fdfffbd67e2eb06f3d00bb9221d63cf7cb85de919b913146704a143f653878de` |

Public delivery awaits founder-provided hosting, address, mail service and access, distribution clearance and independent external WSS testing. Native Linux, physical phones and speaker checks remain open. Follow the [December 23 freeze and December 24 release plan](../../../../tasks/engineering/release-dec24.md).

## Repeat

Use Python 3.10 or later in a full checkout. The evidence verifier runs offline. Live capture uses a clean extraction, .NET 10, Chrome, Playwright, psutil and websockets 15. Choose a fresh output path.

```powershell
python -I -S -B game/qa/entryfire_check.py
python -I -S -B game/qa/entryfire_check.py --port 5081
python -I -S -B game/qa/entryfire_check.py --port 5080
$game = ".local-check/entryfire/player"
$receipt = "game/verification/arda-worlds/entryfire/player.json"
$out = ".local-check/entryfire-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/mixedfire_art.py $game $receipt "$out/aug-art" --aug
python -B game/qa/mixedfire_art.py $game $receipt "$out/awp-art" --awp
python -B game/qa/mixedfire_art.py $game $receipt "$out/famas-art" --famas
python -B game/qa/mixedfire_art.py $game $receipt "$out/galil-art" --galil
python -B game/qa/mixedfire_art.py $game $receipt "$out/mp5-art" --mp5
python -B game/qa/lockstep_worker.py $game $receipt "$out/awp-art/summary.json" "$out/aug-art/summary.json" "$out/worker.json" --famas "$out/famas-art/summary.json" --galil "$out/galil-art/summary.json" --mp5 "$out/mp5-art/summary.json"
python -B game/qa/lockstep_inputs.py $game $receipt "$out/actions.json" --famas --galil --mp5
python -B game/qa/entryfire_pending.py $game $receipt "$out/pending.json"
foreach ($case in "start","touch","order") {
    python -B "game/qa/entryfire_$case.py" $game $receipt "$out/$case"
    if ($LASTEXITCODE) { throw "Failed $case" }
}
```
