# ARDA · AUG, FAMAS and magazine feedback

[Compare both versions](index.html) · [Base models](after/base-sheet.webp) · [Painted models](after/painted-sheet.webp) · [Reload test](after/reload.webp)

Game revision `07e8d23bccb3d680fc0b15dfcbc6bc0c574c345c` updates two original models. The AUG has an olive shell, a recessed side panel and a blue glass reflection inside the optic. The FAMAS has a layered carry handle, recessed vents and more distinct metal edges. The [Gyumri renders](after/rifles.json) use the same camera, lighting, pose and finish as [Sidestep](before/rifles.json). AUG went from 1,128 to 1,374 base faces and FAMAS from 1,067 to 1,391. Both projected muzzle positions stayed fixed. Only slots 22 and 29 changed in the per-weapon draw and idle samples and [210 finish tests](skins.json).

## Controls and results

The Reload button gets an amber border at zero rounds. Press R or tap Reload to refill from reserve. Pressing Fire with an empty magazine and reserve also starts a reload. The turquoise line follows the time remaining on the server. A held trigger stays quiet after a reload until the player presses again.

| Check | [Sidestep](../sidestep/README.md) | Lockback |
| --- | --- | --- |
| [Fire during reload](before/reload.json) | 6 redundant requests in 6 taps | [Zero requests](after/reload.json). The bar tracked remaining time within one pixel. |
| [Primary and secondary fingers held during a new round](before/round.json) | 8 releases sent Crouch or Jump into the next round | [Zero stale commands](after/round.json). All 12 fresh taps fired exactly once. Automatic fire, sprint, scope and reload stopped at reset. |
| Two clients, both teams, six magazines | 87 accepted shots | 42 AUG and 45 FAMAS shots, four completed reloads and eight empty cues in the same order on both clients. |

Chrome emulated touch at 320×568 and 568×320. Separate checks exercised the mouse, Space, Enter, cancellation, dragging off a button and resetting between release and click. [Four movement matches](after/motion.json), [eight trigger cases](after/fire.json), [scoped play](after/score.json), [96 layouts](after/modes.json), [24 rotations](after/rotate.json), [24 rapid changes](rapid.json) and [all 21 slots on both teams](equipment.json) passed. The first paired-room setup timed out waiting for a visible team selector. A fresh run [matched 29 transitions](paired.json) on both clients. Background audio and steps remain off by default.

## Release checks

* [Both teams on 24 maps](worlds.json) passed 384 starts, 3,072 races, 30 bot rooms, 384 pursuits, 364 [cover views](cover.json) and 2,211,840 moving visibility samples. No starts were exposed. The six previously recorded pursuit contacts remain. Speeds and map revisions are unchanged.
* [Local HTTPS and WSS](wss.json) covered full 5v5 and 8v8 rooms, 128 Chrome returns overlapping 576 shots and 16 interrupted reloads during 1,120 shots. [256 upgrades](loop.json), [account verification](https.json) and rejoining the same seat passed.
* [Reload poses](latency.json) on the AK-47 and M4A4 matched [synchronous rendering](still.json) in 112 comparisons. The [68 effect samples](after/effects.json) and 96 sound observations matched Sidestep. AWP 3× aiming passed with WebGL and software rendering.
* The [player](player.json) and [internal server](internal-server.json) ZIPs are local in `../ARDA-Verified-07e8d23/`. All 3,153 extracted player files matched the archive. Both local game ports served 1,253 matching assets. The internal server served 1,248. Only two portraits changed among 320 images. All 13 WAV hashes matched. No public deployment took place. Physical phones, external play, hosting, address, access, mail and distribution approvals remain open.

## Repeat from the repository root

Use fresh output paths and the matching extracted archives. The first check works offline without `--port`. Browser tests use Python Playwright and Chrome. The [prior checkpoint](../sidestep/README.md) lists further controls and rendering checks. Use isolated test profiles.

```powershell
$rev='07e8d23bccb3d680fc0b15dfcbc6bc0c574c345c'
python -I -B game/qa/lockback_check.py --port 5081
node game/qa/firearm_portraits.mjs
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint lockback
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint lockback --out .local-check/lockback-rebuild
$old='.local-check/sidestep/player'
$game='.local-check/lockback/player'
$before='game/verification/arda-worlds/sidestep/player.json'
$after='game/verification/arda-worlds/lockback/player.json'
python -B game/qa/sidestep_rifles.py $old $game .local-check/rifles-again --checkpoint lockback
python -B game/qa/lockback_inputs.py $game
python -B game/qa/lockback_round.py $old .local-check/reset-old --receipt $before --reference
python -B game/qa/lockback_round.py $game .local-check/reset-new --receipt $after
python -B game/qa/lockback_reload.py $old .local-check/reload-old --receipt $before --reference
python -B game/qa/lockback_reload.py $game .local-check/reload-new --receipt $after --before .local-check/reload-old
```

Native movement uses Foldsignal as the reference. The recorded check reused the existing Foldsignal baseline and generated fresh candidate results. Bot pursuit compares against Safestop. With both reference builds available, regenerate the two runs with the following commands.

```powershell
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 $game .local-check/lockback-moves --candidate-release $after
python -B game/qa/roundtrip_chase.py .local-check/safestop-final/zip-fresh/game $game .local-check/lockback-chase
```
