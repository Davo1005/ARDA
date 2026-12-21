# ARDA · Five-SeveN and P250

[Compare in Gyumri](index.html) · [Base models](after/base-sheet.webp) · [Painted models](after/painted-sheet.webp) · [Gun Game](after/ladder/comparison.webp)

Revision `3a95ad48739a3ce1a9bc27a1cdf9ff98a0492a97` updates two first-person models and their selection portraits. In a standard match, press **2** for the Five-SeveN or select **P250** from the loadout. Look for the Five-SeveN’s dark brushed slide, inset rear panel and patterned grip. The P250 has a shorter profile, a tan frame and a steel slide with front and rear grooves.

The [fixed camera](after/rifles.json) shows the same muzzle positions as [Sable](before/rifles.json). Both base meshes fit the 1,400-face limit at 1,296 and 1,324. The painted artwork follows the revised surfaces. The first comparison assumed a fixed overlay size, so the new checks pin the face and vertex counts of all eight meshes. The [210 finish checks](skins.json) found changes only on slots 18 and 31. No cropping appeared in [1,122 samples](edges.json). The gallery passed all eight tabs with mouse and keyboard at widths 320, 568 and 1,280.

## What changed in play

| Two-player Chrome trials | Sable | Hinge |
| --- | --- | --- |
| [Gun Game](before/ladder/summary.json) on both teams, normal and delayed | With the promotion delayed, a shot and reload intended for the M4A4 spent one round from the new pistol on each team. | [Four matches](after/ladder/summary.json) kept 10 loaded and 20 in reserve. Both players observed the same 32 accepted shots, four deliberate reloads and eight respawns. |
| [Weapon selection](before/rack/summary.json) after two aim swipes | Each of six trials with the browser click suppressed needed a second tap to open the list and another to select the weapon. Four ordinary trials passed. | [All ten](after/rack/summary.json) opened and selected on the first tap. Each trial sent one equip command and zero shots. The [four second-finger selections](after/secondary/summary.json) also passed. |
| [Delayed round changes](before/reset/summary.json) at 295 ms | All 16 transitions preserved the spawn. | [All 16](after/reset/summary.json) stayed clean for Fire, Jump, Reload and Scope with either finger. Fresh input worked on both teams. |

The server checks the visible slot sent with Fire and Reload. During promotion it dropped the mismatched commands in the two delayed trials at 446 and 451 ms. Earlier clients that omit the slot retain their prior behaviour. For the loadout, trusted touch input with a deliberately cancelled browser click reproduces the missing-click case. A short tap can complete after 80 ms when its target still matches. The normal click has priority.

[Movement](after/motion.json), [87 shots and four reloads](after/mag/summary.json), [42 selections](equipment.json), [96 layouts](after/modes.json), [24 rotations](after/rotate.json) and [24 rapid switches](rapid.json) passed. Two test runs raced the room lookup and tried to set a guest’s team size after the host took control. Selecting the size before entering the room code resolved the test setup. Both movement and rotation passed on rerun.

## Release checks

* [All 24 maps](worlds.json) passed on both teams with 384 concealed starts, 3,072 races, 30 bot rooms, 384 pursuits and 2,211,840 moving visibility samples. The six prior pursuit contacts remain. The [364 cover views](cover.json), map revisions and speeds match Sable. The existing sound preferences and silent ambience and footsteps defaults are unchanged.
* [Private WSS](wss.json) covered full 5v5 and 8v8 rooms, 128 Chrome returns during 512 shots and 16 interrupted reloads during 1,120 shots. [256 upgrades](loop.json) and [account checks](https.json) passed.
* [AWP scope](touch.json) passed on both teams in isolation. One concurrent run stayed at 1× after the first scope tap following two swipes. [Two further traces](scope-misses.json) showed touch release without a browser click. The amber scope still read 1× after another 380 ms. A third run completed the cyan sequence but failed the count of native rack clicks, which excludes the new fallback. Recheck button actions and browser events separately. Touch tests used Chrome emulation. Physical phones and external networks remain unverified.
* The [player](player.json) and [internal server](internal-server.json) archives are in `../ARDA-Verified-3a95ad4/` on the build computer. All 3,153 extracted player files matched the ZIP. Both loopback ports served 1,253 matching web assets. The internal server served 1,248. Two of 320 images changed. All 13 WAV hashes matched. Hosting, address, mail, access and distribution clearance are pending. No public deployment took place.

## Repeat from the repository root

Use fresh output folders and the matching extracted archives. Omit the port for offline checks. Browser trials use Python Playwright and Chrome. [Sable](../sable/README.md) and [Lockback](../lockback/README.md) describe the earlier control and map suites.

```powershell
$rev='3a95ad48739a3ce1a9bc27a1cdf9ff98a0492a97'
python -I -B game/qa/hinge_check.py --port 5081
node game/qa/firearm_portraits.mjs
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint hinge
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint hinge --out .local-check/hinge-rebuild
$old='.local-check/sable-final/player'
$game='.local-check/hinge-final/player'
$before='game/verification/arda-worlds/sable/player.json'
$after='game/verification/arda-worlds/hinge/player.json'
python -B game/qa/sidestep_rifles.py $old $game .local-check/hinge-renders --checkpoint hinge
python -B game/qa/lockback_inputs.py $game --checkpoint hinge
python -B game/qa/hinge_ladder.py $old .local-check/ladder-old --receipt $before --reference
python -B game/qa/hinge_ladder.py $game .local-check/ladder-new --receipt $after --before .local-check/ladder-old
foreach ($case in 'rack','round') {
    python -B "game/qa/hinge_$case.py" $old ".local-check/$case-hinge-old" --receipt $before --reference
    python -B "game/qa/hinge_$case.py" $game ".local-check/$case-hinge-new" --receipt $after
}
```
