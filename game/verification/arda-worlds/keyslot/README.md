# ARDA · Tec-9, UMP-45 and the AWP scope

[Compare eight views](index.html) · [Base models](after/base-sheet.webp) · [Painted models](after/painted-sheet.webp) · [Switching under delay](after/switch/comparison.webp)

In a standard match, press **8** for the Tec-9 or **9** for the UMP-45. The Tec-9 has a perforated shroud with visible depth, a round rear cap and an extended magazine. The UMP-45 has an open stock, ring sights, a ridged rail and a recessed side panel. Both models use the same geometry in the first-person view and selection portraits. The [Gyumri comparison](after/rifles.json) held the camera and illumination fixed. The muzzle projections match [Hinge](before/rifles.json) for the base and painted versions. The base models have 1,389 and 1,397 faces. Only slots 25 and 26 changed across [210 finish checks](skins.json). No visible cuts appeared in [1,122 foreground samples](edges.json).

## Touch and multiplayer checks

| Trial | Hinge | Keyslot |
| --- | --- | --- |
| [AWP after two aim swipes](before/sight/summary.json) | Suppressing Chrome’s compatibility click lost eight scope taps and two reloads. | [All 12 scope taps](after/sight/summary.json) worked, including four normal taps. The two suppressed-click reloads also worked on the first press. Both players saw 5 loaded and 9 in reserve after a fresh shot and reload. |
| [Drag a second finger 18 pixels inside a tile](before/cancel/summary.json) | Both teams accidentally selected the AWP. | [Neither selected it](after/cancel/summary.json). Eight scrolls, two cancellations and both interrupted scope taps caused zero shots or unwanted selections. Each team then picked two weapons deliberately and opened the scope with a fresh tap. |
| [MP5-SD to Desert Eagle and back](before/switch/summary.json) | With delayed updates, Fire and Reload affected the second MP5-SD on both teams. | [Six matches](after/switch/summary.json) passed. At measured delays of 434 and 427 ms the returned MP5-SD kept 16 loaded and 36 in reserve until a fresh shot and reload left 18 and 33. One-way swaps and normal play also passed. |

The scope and reload buttons wait up to 80 ms for the browser click on a short tap. Releasing a drag with either finger cancels selection. When a player switches away and back, the slot alone cannot distinguish the two visits. Fire and Reload now send the visible equipment counter. The server rejects mismatches. The counter resets on respawn. Previous clients can omit it and retain the previous slot and spawn checks. Refresh both clients to test the new protection.

[Three concurrent Chrome sessions](concurrent.json), including the [main run](touch.json), exercised both teams at 320×568 and 568×320. All 30 scope taps, 18 confirmed equipment changes and six shot and reload sequences passed. The tests use trusted touch events. The controlled missing-click trials cancel the browser’s additional mouse events. The separate concurrent runs leave native event delivery intact. The comparison viewer passed all eight tabs at 320, 568 and 1,280 pixels wide.

## Release checks

* [Movement](after/motion.json), [held controls on return](after/return/summary.json), [295 ms delayed respawns](after/delay/summary.json), [16 delayed round changes](after/reset/summary.json), [Gun Game](after/ladder/summary.json), [42 selections](equipment.json), [87 shots](after/mag/summary.json), [84 standard layouts](after/modes.json), [12 Ranked views](after/ranked.json) and [24 rotations](after/rotate.json) passed. The [36 native shots](room.json) contain 1,152 player snapshots. The verifier checks each new equipment counter and compares every previous field to the Hinge digest.
* [Both teams on 24 maps](worlds.json) passed 384 concealed starts, 3,072 races, 30 bot rooms, 384 pursuits, [364 cover views](cover.json) and 2,211,840 moving sight samples. The six earlier pursuit contacts remain. Map revisions, speeds, volume preferences and the silent defaults for ambience and footsteps are unchanged.
* [Private multiplayer](wss.json) covered full 5v5 and 8v8 rooms, 128 Chrome returns during 592 shots and 16 interrupted reloads during 1,072 shots. [256 upgrades](loop.json) and [account checks](https.json) passed. The [reload timing probe](reload-input.json) checks when the automated R press reaches the page after the first active frame. One press under heavy load arrived at 223 ms, outside the 160 ms test window. [The repeat](rejoin.json) measured 26–65 ms and three concurrent repeats measured 25–50 ms. Check this window again on the release candidate. The compact room test now selects team size before the guest inherits the host settings. The swipe probe waits for a real frame and records button taps separately from equipment changes.
* The [player](player.json) and [internal server](internal-server.json) archives at `a4dd1a9ae992b049e1000357d1ce92a5a1e5e7ff` are stored locally in `../ARDA-Verified-a4dd1a9/`. The 3,153 extracted player files matched the ZIP. Both player ports served all 1,253 web assets. The internal server served 1,248. Two of 320 images changed and all 13 WAV hashes matched. Physical phones and external play remain unverified. Hosting, address, access, mail and distribution approval are pending. No public deployment took place.

## Repeat from the repository root

Use fresh output directories and matching extracted builds. The local folder name `detent-final` refers to the Keyslot player ZIP. The earlier Detent archive is independent. Omit the port for offline verification. Browser tests need Chrome and Python Playwright. [Hinge](../hinge/README.md) lists the earlier input tests.

```powershell
$rev='a4dd1a9ae992b049e1000357d1ce92a5a1e5e7ff'
python -I -B game/qa/keyslot_check.py --port 5081
node game/qa/firearm_portraits.mjs
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint keyslot
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint keyslot --out .local-check/keyslot-rebuild
$old='.local-check/hinge-final/player'
$game='.local-check/detent-final/player'
$before='game/verification/arda-worlds/hinge/player.json'
$after='game/verification/arda-worlds/keyslot/player.json'
python -B game/qa/sidestep_rifles.py $old $game .local-check/keyslot-renders --checkpoint keyslot
python -B game/qa/lockback_inputs.py $game --checkpoint keyslot
python -B game/qa/keyslot_switch.py $old .local-check/keyslot-switch-old --receipt $before --reference
python -B game/qa/keyslot_switch.py $game .local-check/keyslot-switch-new --receipt $after --before .local-check/keyslot-switch-old
foreach ($case in 'scope','cancel') {
    python -B "game/qa/keyslot_$case.py" $old ".local-check/keyslot-$case-old" --receipt $before --reference
    python -B "game/qa/keyslot_$case.py" $game ".local-check/keyslot-$case-new" --receipt $after
}
```
