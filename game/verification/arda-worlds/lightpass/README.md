# ARDA · UMP-45 and map lighting

December 22, Yerevan · [Compare models, opening shots and 24 maps](index.html) · [Runtime 16d06c8c4d63](https://github.com/Davo1005/ARDA/commit/16d06c8c4d63620dbd191f007eea4e48d88cd9d4) · [Previous build](../entryfire/README.md)

## UMP-45

The [new model](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/ump-45.js) has a hooded reflex sight with blue reflections and a red dot. The folding stock has an open frame, a stepped hinge and a textured butt pad. The magazine has fluted sides and a thicker base. The model grew from 1,397 to 1,790 faces. The reload animation moves all 112 magazine faces together, up from 50. The sight is decorative. Aim, grip and muzzle positions, ammunition, damage and skin IDs are unchanged.

| View | Before | After |
|---|---|---|
| Profile | [Base](light/prior/art/profile-0.webp) | [Base](light/current/art/profile-0.webp) |
| Held view | [Cyan](light/prior/art/cyan.webp) · [Amber](light/prior/art/amber.webp) | [Cyan](light/current/art/cyan.webp) · [Amber](light/current/art/amber.webp) |
| Reload | [Amber](light/prior/touch/amber-reload.webp) | [Amber](light/current/touch/amber-reload.webp) |
| After firing | [Cyan](light/prior/touch/cyan-fire-3.webp) | [Cyan](light/current/touch/cyan-fire-3.webp) |

The [art test](light/current/art/summary.json) checked 11 finishes, 44 first-person views against worker results and 24 reload samples. The [worker check](reload/current/worker.json) matched 792 layers across AWP, AUG, FAMAS, Galil AR, MP5-SD and UMP-45. In [4,680 frames](actions.json), 4,104 had separate reload layers and none showed clipping.

In [two touch rooms](light/current/touch/summary.json) players switched to the knife, rotated an emulated handset and interrupted a reload. The game accepted knife presses against snapshots aged 219 and 252 ms. It ignored presses at 805 and 785 ms. Both players completed the next reload and finished with 14 rounds loaded and 31 in reserve. All six shots matched the observers. There were no unsolicited actions in the passing runs.

## Map lighting

[worldTriangles](../../../work/full-game/PrismYard.Server/wwwroot/depot-renderer.js) reuses two shadow samples when adjacent triangles in the same face share a corner. [The light lookup](../../../work/full-game/PrismYard.Server/wwwroot/world-surfaces.js) uses numeric coordinates and one-metre cells. It used to build string keys for four-metre cells. Smaller cells reduce the number of candidate faces per lighting query.

For the [paired test](mesh.json), Chrome ran both packaged renderers on identical scene inputs. Each map had two timed runs per renderer, alternating which one ran first. All 4,159,905 vertices, colours, normals and camera batches matched byte for byte. We also compared 38,025 shadow probes per map, 912,600 total, and the alternate Seoul inspection view with its mask. All 24 revision IDs changed because they include the renderer source.

| Geometry and lighting | Before | After |
|---|---:|---:|
| Sum of medians for the 24 maps | 3,569 ms | 1,889 ms |
| Yerevan median | 351.25 ms | 131.60 ms |
| Yerevan light queries | 203,064 | 140,594 |
| Total occupied cells across individual maps | 16,403 | 202,994 |
| Total face references | 1,833,503 | 4,554,496 |
| Most references in any single cell | 10,275 | 5,956 |

This test times CPU geometry generation after scene data is available. It excludes network, GPU completion and match preparation. Twenty-one maps were faster. Observatory, Rain Gardens and Reedline Conservatory took 4.8, 6.45 and 12.15 ms longer. More references can raise memory use. Measure peak heap and retained data on repeated map changes, especially on low-memory devices.

## Yerevan startup

The [earlier package](light/prior/start/summary.json), [new build under load](light/current/start/summary.json) and [separate repeat](light/quiet/start/summary.json) ran with the Chrome cache disabled, 2× CPU slowdown and a 2 GB memory hint. Each run checked both teams with cold, prepared and blocked equipment workers. Both players fired an M4A4 and switched to the AWP. All 12 shots per run had the expected hand and trace.

| Median CPU interval | Before | Under load | Separate repeat |
|---|---:|---:|---:|
| Geometry | 725.3 ms | 799.25 ms | 362.3 ms |
| Camera batches | 10.45 ms | 20.55 ms | 11.9 ms |
| Normal buffer upload | 6.3 ms | 9.05 ms | 5.5 ms |
| Sunlight pass submission | 7.05 ms | 8.45 ms | 5.7 ms |

The earlier run had two normal uploads of 139.6 and 171.6 ms. The median measured duration of the sun direction uniform rounded to zero. The earlier 364–455 ms interval between initial upload and sunlight submission did not repeat. These measurements can include driver waits. Load differed between runs so they cannot establish an overall startup speedup. In the separate repeat, the six joins took 915.8–1,034.4 ms to reach map readiness. The first M4A4 trace appeared 23.9–32.6 ms after input.

## Multiplayer and timing

In [13 Melbourne 5v5 rooms](entry/current/order/summary.json) all 2,080 ordered deliveries and all 234 observer receipts for the 26 first shots arrived. The maximum server gap was 81 ms in isolated rooms and 89 ms in concurrent rooms. Comparing listeners found no missing intermediate timestamps. A pause shared by every listener would escape that check.

The [first braking test](brake-loaded.json) missed an exact boundary sample at 97.7–100% host load. In run 12, an 8v8 player's contact counter rose from zero to one across a 92 ms interval. The first sample after contact was already 14.517 mm beyond the end of the wall and 0.377 mm past the contact plane. No recorded position was inside the wall. There were 19 unmatched samples across 8v8 listeners. The overlapping 5v5 games delivered 1,280 ordered events. The checker requires this original observation to fail the strict boundary test and verifies it separately.

In the [strict repeat](light/current/brake/summary.json), normal, minimum-hold and confirmed sprints each reached the wall in four of four attempts. Four deliberately delayed controls stopped short. The 292 frames had no unmatched samples. All 1,280 ordered deliveries arrived in the overlapping rooms. The [separate 18-room test](scope/current/brake.json) passed six normal contacts, six short controls and six minimum-hold contacts.

The first UMP-45 touch attempt reached a stale snapshot at 624 ms. The next attempt captured the magazine at 378 ms remaining, outside the 440–640 ms window. Earlier MP5-SD and Galil AR captures also missed timing windows. A further Galil capture sampled “Fired” before “Ready”. The [passing test](timing/current/touch/summary.json) recorded 335 and 336 ms from a dropped command to reload. In one AWP observer trial, the clients disagreed on the input timestamp. Another attempt timed out during registration. The [completed repeat](reload/current/peer/summary.json) matched both sides over 1,050 frames. The [selection test](timing/current/swap/summary.json) showed 64 correct first frames and 201–480 ms for four switches. Keep timing checks under contention on the freeze list.

The [trace lifetime check](ending/current/motion/summary.json) now records fractional ages. Previously it rounded 229.75 ms to 230 ms. A dedicated renderer check sees eight faces at 229.75 ms and zero at both 230 and 230.25 ms. The game still removes the effect at 230 ms.

## Release checks

* [All 24 worlds](worlds.json) ran on both teams with eight seats per side. Of 2,211,840 moving sight samples, 596,772 were visible. No spawn seats were exposed. No fixed visit hit a wall. Six earlier pursuit contacts remain. [Movement](movement.json) matched 7,680 trajectories and 80 corner cases.
* [17 firearm rooms](rooms.json) exercised 1,332 shots and 102 reloads, including 34 cancellations. [68 authenticated returns](handoff.json), [local HTTPS and WSS](wss.json), two concurrent 8v8 rooms on each of the [player](twoplayer.json) and [internal server](twoserver.json) packages, and all five modes passed.
* The three [ordered delivery checks](orders-3.json) peaked at 107, 93 and 156 ms between adjacent server timestamps. All 1,664 ordered deliveries per run matched. The [repeat](orders-repeat.json) peaked at 69 ms. These intervals include simulation and delivery scheduling. The 64 cover runs saw 64 contacts with a peak server interval of 176 ms. There were 46 unmatched intermediate samples across the [first leave](leave1.json), [first hold](hold1.json), [second hold](hold2.json) and [second leave](leave2.json) runs.
* Both teams retested sprint, crouch, knife travel, scoped fire, Gun Game, replay, rewards, reconnection and [audio choices](audio/summary.json). Ambience and footsteps stay silent until selected.

## Local packages

The [file comparison](comparison.json) limits web changes to three modules and their compressed copies. [Both ZIPs rebuilt identically](reproduced.json). [Rollback](recovery.json) used isolated profiles.

| Package | SHA-256 |
|---|---|
| [Local player](player.json) | `e4b484db368545aadad0dfdfc18e633ff9fa7b3898e59a1e082f0d5b9ac04a1e` |
| [Internal server](internal-server.json) | `91272a275e942a0ac14d6f1dfb0ffb7aaa87b450765a5cfdfda0080946e01419` |

Public delivery awaits founder-provided hosting, address, mail service and access, distribution clearance and independent external WSS testing. Native Linux, physical phones and speaker checks remain open. Follow the [December 23 freeze and December 24 release plan](../../../../tasks/engineering/release-dec24.md).

## Repeat

Use Python 3.10 or later in a full checkout. The evidence verifier runs offline. Live capture uses both player archives extracted under their respective checkpoint directories, .NET 10, Chrome, Playwright, psutil and websockets 15. Choose a fresh output path.

```powershell
python -I -S -B game/qa/lightpass_check.py
python -I -S -B game/qa/lightpass_check.py --port 5081
python -I -S -B game/qa/lightpass_check.py --port 5080
$game = ".local-check/lightpass/player"
$receipt = "game/verification/arda-worlds/lightpass/player.json"
$out = ".local-check/lightpass-repeat"
New-Item -ItemType Directory -Path $out
foreach ($id in "aug","awp","famas","galil","mp5","ump") {
    python -B game/qa/mixedfire_art.py $game $receipt "$out/$id-art" "--$id"
    if ($LASTEXITCODE) { throw "Failed $id" }
}
python -B game/qa/lockstep_worker.py $game $receipt "$out/awp-art/summary.json" "$out/aug-art/summary.json" "$out/worker.json" --famas "$out/famas-art/summary.json" --galil "$out/galil-art/summary.json" --mp5 "$out/mp5-art/summary.json" --ump "$out/ump-art/summary.json"
python -B game/qa/lockstep_inputs.py $game $receipt "$out/actions.json" --famas --galil --mp5 --ump
python -B game/qa/lightpass_mesh.py ".local-check/entryfire/player" $game "$out/mesh.json"
foreach ($case in "start","touch","brake") {
    python -B "game/qa/lightpass_$case.py" $game $receipt "$out/$case"
    if ($LASTEXITCODE) { throw "Failed $case" }
}
```
