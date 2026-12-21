# P90, XM1014 and returning to a match

[Compare the models](index.html) · [Base](after/base-sheet.webp) · [Finishes](after/painted-sheet.webp) · [Reconnection](after/return/comparison.webp)

Select the P90 in the rack or press **4** for the XM1014 in a standard match. The P90 has a curved body, an amber magazine along the top and a blue sight lens. The XM1014 has a vented stock, a ribbed fore-end, two distinct tubes and a ring sight. First-person models and portraits share the geometry. The base meshes use 1,341 and 1,369 faces. The [Gyumri captures](after/rifles.json) preserve the [previous camera and muzzle projections](before/rifles.json). The [210 finish checks](skins.json) limit visual changes to slots 32 and 21. All 17 firearm families passed 11 portrait checks each. The comparison viewer passed eight tabs at widths of 320, 568 and 1,280 pixels.

## What a player sees

| Match | Keyslot | Tumbler |
| --- | --- | --- |
| Switchyard, two players reloading while one switches away and back | [All four returns](before/return/summary.json) showed a false round start. | [All four](after/return/summary.json) announced reconnection. All eight initial joins still announced round start. The interrupted MP5-SD kept 17 loaded and 36 in reserve. Each returning player kept the 1–0 score, 50 health and 1 XP. A fresh shot and reload left 18 and 34. The other player finished reloading with 12 and 22. Delayed actions at 428 and 432 ms were ignored. |
| A tap loses focus before the 80 ms fallback runs | [Eight stale actions](before/focus/summary.json) selected a tile, toggled the scope, interrupted the rack or reloaded. | [24 cases](after/focus/summary.json) on both teams recorded zero stale actions. One deliberate tap still worked after changing focus, pausing and reconnecting. |
| Yerevan, two tabs per browser profile | [The older tab](before/audio/summary.json) overwrote saved choices. Muting in the other tab left the match audible. | [Both players](after/audio/summary.json) muted their live game from another tab. Gain and active environment nodes fell to zero. Unmuting restored each mix. Cyan kept volume 40 with ambience only and amber kept 70 with steps only across two returns each. New profiles start at 65 with ambience and footsteps off. |

## Multiplayer and release checks

* [Both teams on all 24 maps](worlds.json) passed 384 concealed starts, 3,072 races, 30 bot rooms, 384 pursuits, [364 cover views](cover.json) and 2,211,840 moving sight samples. The six previous pursuit contacts remain. Map revisions and server rules were unchanged.
* [Private multiplayer](wss.json) covered full 5v5 and 8v8 rooms, 128 Chrome returns during 592 shots and 16 interrupted reloads during 1,088 shots. [256 upgrades](loop.json) and [HTTPS account checks](https.json) passed. The [native room](room.json) recorded 1,152 player snapshots and 36 shots. See [movement](after/motion.json), [42 selections](equipment.json), [standard modes](after/modes.json), [ranked views](after/ranked.json), [24 rotations](after/rotate.json) and [24 rapid sequences](rapid.json).
* In the first loaded run the test held a late rendering reply for only 307 ms. It now times the required 500 ms from receipt of that reply. In the [repeat](rejoin.json) the shortest hold was 630 ms and immediate R presses arrived 43–88 ms after the first active frame, inside the existing 160 ms window. The [round change test](after/reset/summary.json) now selects size before entering the host code because the guest inherits the room size.
* The [player](player.json) and [internal server](internal-server.json) were built from `6f1d3865e62c14c2831bc8c3c764b339dd7d78bf`. Local archives are in `../ARDA-Verified-6f1d386/`. All 3,153 extracted player files matched the ZIP. Ports 5080 and 5081 each served 1,253 verified assets. The internal package served 1,248. The [media inventory](media.json) retains its original source audit. Only two portraits changed among 320 images. All 13 WAV digests matched.
* Chrome emulated touch input. Physical phones and external network play still need testing. No public deployment took place. Hosting, address, access, mail and media distribution approval are outstanding.

## Repeat from the repository root

Use matching extracted builds, fresh output directories, Chrome and Python Playwright for the browser runs. Omit the port for offline verification. [Keyslot](../keyslot/README.md) lists the previous tests.

```powershell
$rev='6f1d3865e62c14c2831bc8c3c764b339dd7d78bf'
python -I -B game/qa/tumbler_check.py --port 5081
node game/qa/firearm_portraits.mjs
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint tumbler
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint tumbler --out .local-check/tumbler-rebuild
$old='.local-check/detent-final/player'
$game='.local-check/tumbler-final/player'
$before='game/verification/arda-worlds/keyslot/player.json'
$after='game/verification/arda-worlds/tumbler/player.json'
python -B game/qa/sidestep_rifles.py $old $game .local-check/tumbler-renders --checkpoint tumbler
python -B game/qa/lockback_inputs.py $game --checkpoint tumbler
python -B game/qa/tumbler_return.py $old .local-check/tumbler-return-old --receipt $before --reference
python -B game/qa/tumbler_return.py $game .local-check/tumbler-return-new --receipt $after --before .local-check/tumbler-return-old
foreach ($case in 'audio','focus') {
    python -B "game/qa/tumbler_$case.py" $old ".local-check/tumbler-$case-old" --receipt $before --reference
    python -B "game/qa/tumbler_$case.py" $game ".local-check/tumbler-$case-new" --receipt $after
}
```
