# ARDA · MP5-SD, Desert Eagle and delayed input

[Interactive comparison](index.html) · [Base models](after/base-sheet.webp) · [Painted models](after/painted-sheet.webp) · [Touch comparison](after/switch/comparison.webp)

Revision `f6df8255d09dcadfe6282450fd0cd2fec12305d9` updates the first-person models, both portraits and the controls. Select the MP5-SD with 7 or Desert Eagle with 6. The [matched Gyumri frames](after/rifles.json) show the MP5-SD’s ribbed grip, dark barrel housing and ring sight and the Desert Eagle’s brushed slide and two bright rear dots. The base meshes have 1,393 and 1,302 faces. Muzzle projections match [Lockback](before/rifles.json). The pistol finish is clipped against the revised slide triangles, so its painted mesh is checked separately. Only those two slots changed in the [210 finish comparisons](skins.json).

## Multiplayer results

| Trial | Lockback | Sable |
| --- | --- | --- |
| [Incoming snapshots delayed 295 ms](before/delay/summary.json) | Old movement moved Amber 1.475 units and Cyan 2.8002 after a defeat. | [Zero displacement](after/delay/summary.json) on both teams. [Older clients](after/legacy/summary.json) also stopped at spawn. |
| [Switch with a button held](before/switch/summary.json) | Four unintended reloads and two stale zooms. | [None](after/switch/summary.json). Fresh Fire, Reload and 3× worked. Crouch and the movement pad remained independent of the weapon. |
| [Second finger on Open loadout](before/rack/summary.json) | The list stayed closed in four trials. | [Four successful selections](after/rack/summary.json), including two while sprinting. Opening the list releases the pad. Each selection sent one equip request. |

The client echoes its latest observed spawn counter. The server rejects stale actions for that player. The fallback checks timestamped input, jumps and shots from older clients against the most recent defeat. The [mixed run](after/legacy/summary.json) verified 530 distinct previous-client files per browser, with 81 timestamped commands and zero spawn counters. [Rejoining](after/return/summary.json) preserved both players’ seats. [Twelve round transitions](after/round/summary.json), [87 shots and four reloads](after/mag/summary.json), [42 selections](equipment.json), [96 layouts](after/modes.json), [24 rotations](after/rotate.json) and [24 rapid switches](rapid.json) passed. Chrome emulated mobile touch. Existing volume choices and the silent background and step defaults are unchanged.

## Release status

* [Both teams across 24 maps](worlds.json) passed 384 starts, 3,072 races, 30 bot rooms, 384 pursuits, 364 [cover views](cover.json) and 2,211,840 moving visibility samples. All starts remained concealed. The six prior pursuit contacts remain. Speeds and map revisions are unchanged. The first native run exposed a reflection incompatibility. The final build restores the original single-argument spawn entry point and passed the full rerun.
* [Private multiplayer](wss.json) covered full 5v5 and 8v8 rooms, 128 Chrome returns during 512 shots and 16 interrupted reloads during 1,120 shots. [256 upgrades](loop.json) and [account checks](https.json) passed. One background callback arrived at 397 ms during a busy run. The [isolated rerun](rejoin.json) met the 500 ms test window.
* [Scoped touch](touch.json) and six additional landscape swipe and select trials passed in isolation. A concurrent test intermittently missed opening the rack immediately after a horizontal swipe. Keep this case open through the next compact-screen run. Physical devices and external play remain unverified.
* The [player](player.json) and [internal server](internal-server.json) archives are local in `../ARDA-Verified-f6df825/`. The extracted 3,153 player files match the ZIP. Both loopback ports served all 1,253 web assets and the private server served 1,248. Two portraits changed in the 320-image inventory. The 13 WAV hashes matched. Hosting, address, mail, access and distribution approvals are pending. No public deployment took place.

## Repeat from the repository root

Use fresh output directories and the matching extracted archives. Omit the port for offline checks. Python Playwright and Chrome are needed for browser tests. [Lockback](../lockback/README.md) documents the map and handling suites.

```powershell
$rev='f6df8255d09dcadfe6282450fd0cd2fec12305d9'
python -I -B game/qa/sable_check.py --port 5081
node game/qa/firearm_portraits.mjs
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint sable
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint sable --out .local-check/sable-rebuild
$old='.local-check/lockback/player'
$game='.local-check/sable-final/player'
$before='game/verification/arda-worlds/lockback/player.json'
$after='game/verification/arda-worlds/sable/player.json'
python -B game/qa/sidestep_rifles.py $old $game .local-check/sable-renders --checkpoint sable
python -B game/qa/lockback_inputs.py $game --checkpoint sable
python -B game/qa/sable_rack.py $old .local-check/rack-old --receipt $before --reference
python -B game/qa/sable_rack.py $game .local-check/rack-new --receipt $after
python -B game/qa/sable_switch.py $old .local-check/switch-old --receipt $before --reference
python -B game/qa/sable_switch.py $game .local-check/switch-new --receipt $after --before .local-check/switch-old
foreach ($ms in 0,295) {
    python -B game/qa/sable_return.py $old ".local-check/return-old-$ms" --receipt $before --reference --delay-ms $ms
    python -B game/qa/sable_return.py $game ".local-check/return-new-$ms" --receipt $after --delay-ms $ms
}
```
