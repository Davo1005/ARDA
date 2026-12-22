# ARDA · MP7 reloads and memory after changing maps

December 22, Yerevan · [View the MP7, team captures and 48 visits](index.html) · [Game a84a0ad0c485](https://github.com/Davo1005/ARDA/commit/a84a0ad0c4851a9746dcb7ad4c092466a4b28d26) · [Previous build](../lightpass/README.md)

## What changed in the MP7

The [MP7](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/mp7.js) now has a compact tubular sight, a metal mount and a recessed blue lens with a small illuminated point. The rear pad and sliding bars have new edges and shadows. All 86 faces of the magazine, including the thicker base and the markings, move together. The sight is a visual detail. The room still controls aim, fire rate and ammunition. The hand and muzzle anchors are unchanged.

| View | Before | After |
|---|---|---|
| Side | [Base](line/prior/art/profile-0.webp) | [Base](line/current/art/profile-0.webp) |
| Held | [Cyan](line/prior/art/cyan.webp) · [Amber](line/prior/art/amber.webp) | [Cyan](line/current/art/cyan.webp) · [Amber](line/current/art/amber.webp) |
| Painted | [Berry Finch](line/prior/art/profile-1.webp) | [Berry Finch](line/current/art/profile-1.webp) |

[All 11 looks](line/current/art/summary.json) changed by 462 faces each. The base grew from 1,382 to 1,844. The background and foreground renderers matched in 44 first-person views. During development, the layer check caught a missing animation path for slot 28. The edge test then caught the support thumb being cropped as it moved to the magazine. A worker check caught a missing MP7 branch that forced the game to prepare the layers on the main thread. These problems were corrected in the [reload path](../../../work/full-game/PrismYard.Server/wwwroot/long-emitter-view.js), [support hand crop](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/firearm-studio.js) and [reload worker](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/reload-worker.js).

The final [worker test](reload/current/worker.json) compared 924 layers across seven weapons. The [motion test](actions.json) inspected 5,460 frames, including 4,788 with separate moving layers, at both render sizes during walking, sprinting and crouching. No cropped edge reached the visible area. The [additional 24 comparisons](line/current/poses.json) exercise the instant the hand meets the magazine and its return at 62% of the animation. This check replays the same Canvas translations and rotations. At that angle, flattening a transform through getTransform and setTransform introduced pixel differences even when using the identical source canvas. The original six timing checks per team and size still pass unchanged.

[Two touch rooms](line/current/mp7/summary.json) exercised a held press, a rotated screen, a knife swap, an interrupted reload and a second completed reload. [Cyan after firing](line/current/mp7/cyan-fire-3.webp) · [Amber during reload](line/current/mp7/amber-reload.webp). Both clients agreed on the six shots. Both players finished with 16 loaded and 35 in reserve. On Cyan and Amber the test switched weapons after 257 and 367 ms. Releasing the old touches at 785 and 766 ms did not fire an extra shot.

## Lighting memory

The renderer and the player's hands look up shadows in the same scene. Previously a WeakMap retained the lookup for every scene whose module still held its geometry. After visiting all 24 maps twice, the old browser still retained results from 41 of those 48 calls. Some calls returned the same function. The [one-entry cache](../../../work/full-game/PrismYard.Server/wwwroot/world-surfaces.js) now shares a grid during setup and discards the previous entry. Active views keep their own references. A return to an earlier map can require rebuilding its grid.

[Previous run](line/prior/heap/summary.json) · [Current run](line/current/heap/summary.json). Each package ran in a new Chrome process on this Windows computer. One WebGL view visited the maps in alphabetical order with Yerevan last, twice. Each visit produced a heap sample after setup, then a second sample after Chrome collected unreferenced objects. Heap sizes use Runtime.getHeapUsage usedSize, in MiB. The raw files also record backingStorageSize separately.

| Measurement | Previous | Current |
|---|---:|---:|
| JavaScript heap after the first 24 visits and collection | 378.22 MiB | 216.26 MiB |
| JavaScript heap after 48 visits and collection | 378.74 MiB | 216.72 MiB |
| Highest observed pre-collection sample | 497.37 MiB | 337.91 MiB |
| Median normal upload | 0.1 ms | 0.3 ms |
| Longest normal upload | 11.9 ms | 21.5 ms |
| Median setup on the second lap | 66.3 ms | 112.55 ms |

The test compares geometry, colour and normal buffer hashes against the previous [24-map baseline](../lightpass/mesh.json) on both visits. Every hash matched. [Yerevan before](line/prior/heap/yerevan-cyan.webp) · [Yerevan after](line/current/heap/yerevan-cyan.webp) · [Melbourne before](line/prior/heap/melbourne-amber.webp) · [Melbourne after](line/current/heap/melbourne-amber.webp).

Sampled heap sizes do not cover all browser or GPU memory and can miss peaks. Both Chrome sessions used the same Windows host. Concurrent tests changed the load between measurements. In [paired visits](revisit.json), Chrome opened the two packages side by side. After one warm-up, the order switched between visits and Chrome collected unused objects before each measurement. Median setup over four returns rose from 27.6 to 32.75 ms in Observatory, 33.6 to 47.85 ms in Rain Gardens, 38.3 to 48.25 ms in Reedline Conservatory and 208.55 to 213.95 ms in Yerevan. This timing includes rebuilding the lighting grid. Retest the three smaller maps on constrained hardware. The [separate Yerevan start](line/current/start/summary.json) checked both teams at 2× CPU slowdown with a 2 GB hint and 12 opening shots. All 625 inspected frames used the expected weapon. With other tests active, the two cold normal buffer uploads took 472.5 and 404.3 ms. The other four uploads took 6.3–7.4 ms. An [isolated repeat](line/isolated/summary.json) on the same installation recorded 5.7 and 7.4 ms on cold entry and 5.3–5.9 ms for the next four uploads. All 610 frames and 12 shots passed. The slowdown was intermittent. These timings measure time inside the WebGL call and do not determine the cause.

## Melbourne contact

The first [8v8 test](../lightpass/brake-loaded.json) recorded a wall contact but no exact wall position across a 92 ms gap. That raw observation remains a failing sample under the original exact-coordinate rule.

[Earlier replay](line/prior/contact/summary.json) · [Current replay](line/current/contact/summary.json). The native test loads the game assembly from each archive. It uses the four positions before the gap to reconstruct the approach. All four agree to within 1 ms on the start of acceleration. A 92 ms advance and the same advance split at 60 Hz give the same endpoint. At 66.667 ms, the player reaches x = 7.444424 and z = −22.935 m. The player slides clear of the corner before the next recorded position. The 1 ms reference first hits at 64 ms. Nine runs vary the interval from 91.001 to 92.999 ms and the subdivision rate from 60 to 1,000 Hz. The 92 ms reconstruction ends 1.927 mm from the original observation. It demonstrates a possible trajectory. The unrecorded intermediate server steps remain unknown.

[Sixteen live 8v8 rooms](line/current/contact/summary.json) reported 295 frames. Four regular approaches reached the wall. All four deliberately shortened approaches stopped early. Four with a minimum hold and four that waited for confirmation reached it. Eight simultaneous 5v5 rooms delivered all 1,280 ordered messages. No observed contact lacked a matching sample. The separate [18-room brake test](scope/current/brake.json) repeated the six expected contacts, six short stops and six contacts with the minimum hold.

## Delayed inputs

[AWP before](line/prior/peer/summary.json) · [AWP after](line/current/peer/summary.json). Each package ran both teams at normal and 2× CPU slowdown. The tests held the observer's messages while the shooter switched to the knife and resumed reloading. In four current trials, 1,040 packets and 2,101 frames covered eight shots. All 28 paired events carried matching times. The observer saw the delayed shots after 2,302, 2,226, 2,564 and 2,478 ms. In a separate replay the test fed measured timestamps into the packaged PlayerOutbox. A later periodic update could replace an unread completion tick and shift the observer's time by 44–47 ms. The next shot and the seven state transitions stayed intact. This explains a possible source of observer timestamp differences. The previous failure did not record enough data to establish its cause.

[Galil AR before](line/prior/touch/summary.json) · [Galil AR after](line/current/touch/summary.json). The game may receive permission to fire while the previous rendered frame still says Fired. In one amber sample the permission arrived after 187.0 ms and the first Ready frame appeared at 193.6 ms. The test records network, renderer and HUD clocks separately. The new Amber capture recorded permission at 189.4 ms and the Ready frame at 190.4 ms. Both teams completed six shots in total, with no unintended fire after four stale contacts. Three attempts at the older touch test sampled the transition one frame too early. It now waits for permission and the rendered Ready label before starting the next timed operation. The assertions for the captured frames remain in place.

The earlier [stalled trial](line/stalled/summary.json) remains a required negative control. The final Galil AR shot reached the server and observer. The shooter's frames were 288.4 ms apart and the first following frame came about 234.3 ms after the pulse. Both the 180 ms label and the 220 ms tracer had expired. Keep this on the freeze list. A later success cannot rule out other pauses on a busy host.

## Package checks

* Both teams ran [all 24 worlds](worlds.json) with 384 starting seats, 2,368 bot visits, zero exposed spawns and six previous pursuit contacts. The [movement comparison](movement.json) matched the prior 7,680 trajectories and 80 corner cases.
* [17 firearm rooms](rooms.json) covered 1,332 shots, 102 reloads and 34 cancellations. [68 authenticated returns](handoff.json), [local HTTPS and WSS](wss.json), two simultaneous 8v8 rooms per [player](twoplayer.json) and [internal server](twoserver.json) package and five modes passed. [Saved audio choices](audio/summary.json) keep ambience and footsteps off until selected.
* [Four local ordering runs](orders-repeat.json) delivered all 1,664 messages each. Maximum gaps were 74, 72, 95 and 64 ms. [Alternating leave and hold tests](hold1.json) reported 64 contacts with zero unmatched samples and a maximum server gap of 96 ms. [Melbourne opening](entry/current/order/summary.json) delivered all 2,080 ordered messages in 13 rooms.
* The [archive comparison](comparison.json) limits web changes to five modules and their compressed copies. Both packages [rebuilt identically](reproduced.json). [Rollback](recovery.json) used isolated profiles.

| Package | SHA-256 |
|---|---|
| [Local player](player.json) | `f3c204d209ae7e0f07ca9b26afd2132d77fd85413fdac1719ed2cef47fc4b231` |
| [Internal server](internal-server.json) | `788ba9ecdb131a407ed1c9693d179ca7b1a6390a2476df4dcd550cd0d85a45d8` |

Two other touch tests needed a second run. [First draw](opening/current/touch/summary.json) initially timed out waiting for the knife. In the [opening test](entry/current/touch/summary.json), initial timings of 686 and 181 ms missed the window. The repeat measured 311 and 224 ms. Keep both first attempts on the device retest list.

Public delivery awaits founder hosting, address, mail and access, distribution clearance and a test with two independent external WSS clients. Native Linux, physical phones and speaker checks remain open. See the [release plan](../../../../tasks/engineering/release-dec24.md).

## Repeat

Use a full checkout and Python 3.10 or later. For fresh captures, use clean extractions of the current and previous local player packages, .NET 10 SDK, Chrome, Playwright, psutil and websockets 15. Select a new output directory.

```powershell
python -I -S -B game/qa/linewatch_check.py
python -I -S -B game/qa/linewatch_check.py --port 5081
python -I -S -B game/qa/linewatch_check.py --port 5080
$game = ".local-check/linewatch-verified/player"
$receipt = "game/verification/arda-worlds/linewatch/player.json"
$out = ".local-check/linewatch-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/mixedfire_art.py $game $receipt "$out/mp7" --mp7
python -B game/qa/linewatch_pose.py $game $receipt "$out/mp7/summary.json" "$out/poses.json"
python -B game/qa/lightpass_touch.py $game $receipt "$out/hand" --weapon mp7
python -B game/qa/lightpass_start.py $game $receipt "$out/start"
python -B game/qa/linewatch_revisit.py ".local-check/lightpass/player" $game "$out/revisit.json"
foreach ($case in "heap","contact","peer","touch") {
    python -B "game/qa/linewatch_$case.py" $game $receipt "$out/$case"
    if ($LASTEXITCODE) { throw "Failed $case" }
}
```
