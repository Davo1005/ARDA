# ARDA · Moving, aiming and firing by touch

[Slide between both versions](index.html) · [Base finishes](after/base-sheet.webp) · [Painted finishes](after/painted-sheet.webp) · [Touch controls](after/movement.webp)

Game revision `80b61a2702a2e4ee2bcdad918332dfd06085a8a7` replaces flat surfaces on the AK-47 and M4A4 with layered wood grain, distinct metal edges and polymer detail. The [Gyumri comparison](after/rifles.json) uses the same camera, pose and game renderer for each build. The base meshes have 1,398 and 1,389 faces respectively. Both muzzle positions match the earlier models. All 210 finishes were checked. Only slots 19 and 33 changed in the isolated draw and idle comparisons.

## Play and results

On a touchscreen, drag inside the left circle to walk. Drag to the rim to sprint. Use Jump or toggle Crouch. A second finger can turn the view or fire. Hold Fire for automatic weapons. The AWP 3× button remains a toggle. Keyboard and mouse controls are preserved.

| Check | [Eyepiece](../eyepiece/README.md) | Sidestep |
| --- | --- | --- |
| [Moving and aiming](before/motion.json) | No movement pad in a match | [Four two-player matches](after/motion.json) across 320×568 and 568×320. Both teams walked, jumped, crouched, turned, fired and sprinted. Release, cancel and rotation stopped movement. |
| [Scoped score](before/score.json) | 36–39 px of the upper edge covered | [Eight landscape views](after/score.json) with at least 40 px clearance. Clock, score and leave button remained visible. |
| [Touch trigger](before/fire.json) | Four shots on release and none with a second finger | [Eight actions](after/fire.json) produced 11 accepted shots while held. No extra shot on release. The revolver fired once per press. Two automatic shots registered while aiming with the other finger. |

Chrome emulated touch on local test servers. Physical phones and external internet play remain unverified. The [84 unranked layouts](after/modes.json) and [12 Ranked views](after/ranked.json) passed. Both teams [selected all 21 weapons](equipment.json). All 34 firearm taps consumed one round each. Eight out-of-range knife taps correctly left the pulse count unchanged. [24 rotations](after/rotate.json) and [24 rapid changes](rapid.json) passed. The [scope and reload replay](after/scope.webp) kept magnification through a shot and reload. Neither background audio nor steps starts by default.

## Release checks

* [Both teams on 24 maps](worlds.json) passed 384 starts, 3,072 races, 30 bot rooms, 384 pursuits, 364 cover frames and 2,211,840 moving visibility samples. The six previously logged pursuit contacts remain. No exposed starts appeared. Speeds and map revisions did not change.
* [Private multiplayer](wss.json) covered 5v5 and 8v8 rooms, 128 Chrome returns during 544 shots, 16 interrupted reloads during 1,104 shots, and reconnects with crouch and knife sprint. [256 upgrades](loop.json) and [account verification](https.json) passed on loopback.
* [Reload images](latency.json) matched the [same artwork rendered without a worker](still.json) in all 112 pose comparisons. The previous cache fixture contained earlier rifle images. The new [cache run](cache.json) uses the matching 22 finishes. [Effect checks](after/effects.json) retained all 68 shot origins, targets, hit markers and central rings. One whole-frame pixel count changed by one. All 96 audio observations matched.
* [Player](player.json) and [internal server](internal-server.json) archives are local in `../ARDA-Verified-80b61a2/`. All 3,153 extracted player files matched the ZIP. Both game ports served 1,253 matching assets. The internal server served 1,248. Only the two rifle portraits changed in the 320-image manifest. Hosting, address, mail, access and distribution clearance remain pending.

## Repeat from the repository root

Use fresh output paths and matching extracted packages. The first check runs offline when the port is omitted. See [Eyepiece](../eyepiece/README.md) and [Deckview](../deckview/README.md) for dependencies and further regression checks. Keep test profiles isolated.

```powershell
$rev='80b61a2702a2e4ee2bcdad918332dfd06085a8a7'
python -I -B game/qa/sidestep_check.py --port 5081
node game/qa/firearm_portraits.mjs
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint sidestep
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint sidestep --out .local-check/sidestep-rebuild
$old='.local-check/eyepiece/player'
$game='.local-check/sidestep/player'
$before='game/verification/arda-worlds/eyepiece/player.json'
$after='game/verification/arda-worlds/sidestep/player.json'
python -B game/qa/sidestep_rifles.py $old $game .local-check/rifle-views
python -B game/qa/deckview_slots.py $game .local-check/rifle-slots --receipt $after
python -B game/qa/sidestep_motion.py $old .local-check/pad-old --receipt $before --reference
python -B game/qa/sidestep_motion.py $game .local-check/pad-new --receipt $after --before .local-check/pad-old
python -B game/qa/sidestep_score.py $old .local-check/edge-old --receipt $before --reference
python -B game/qa/sidestep_score.py $game .local-check/edge-new --receipt $after
python -B game/qa/sidestep_fire.py $old .local-check/hold-old.json --receipt $before --reference
python -B game/qa/sidestep_fire.py $game .local-check/hold-new.json --receipt $after
python -B game/qa/parallax_latency.py $game .local-check/rifle-sync --main-thread --trials 1
python -B game/qa/parallax_latency.py $game .local-check/rifle-layers --compare .local-check/rifle-sync
python -B game/qa/breech_finishes.py $game .local-check/rifle-colors
python -B game/qa/parallax_cache.py $game .local-check/rifle-cache.json --finishes .local-check/rifle-colors/results.json
```
