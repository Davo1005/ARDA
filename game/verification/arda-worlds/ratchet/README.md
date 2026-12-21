# MP7, MAC-10 and automatic fire

[Browse all 17 weapons](index.html) · [Before and after](compare.html) · [Gyumri base views](after/base-sheet.webp) · [Berry Finch and Paper Parade](after/painted-sheet.webp)

Both weapons are available in the standard loadout. The MP7 has an open sliding stock, recessed grip pads and a warm receiver. The MAC-10 has a folding metal stock, a brass-colored front strap and an open rear sight. The [new base meshes](after/rifles.json) use 1,382 and 1,361 faces. The [previous camera and muzzle positions](before/rifles.json) match the new ones for both base and painted views. Only slots 28 and 34 changed in [210 finish checks](skins.json). All [1,122 foreground samples](edges.json) cleared the clipping test.

The offline catalog combines 17 first-person captures of the base models with the player's own side renderer. Each weapon has its base appearance and ten finishes, giving 187 distinct model and finish combinations. Choose a weapon, cycle through its finishes or press **Խաղում** for the first-person view. Open **Մինչև և հետո** to drag the comparison slider. The gallery passed at 320, 568, 736 and 1,280 pixels. It is a QA page in the repository and adds no downloads to matches.

## What changed in play

| Trial | Tumbler | Ratchet |
| --- | --- | --- |
| Hold Space and press 1 on the M4A4 | [Cyan](before/fire/cyan-reselected.png) and [amber](before/fire/amber-reselected.png) both stopped after three shots with nine rounds left. | [Cyan](after/fire/cyan-reselected.png) and [amber](after/fire/amber-reselected.png) both fired all 12. A real weapon change still released the trigger. |
| Change weapons during automatic fire and with an empty magazine | [Both players](before/fire/summary.json) rejected stale Fire and Reload. | [Six swaps](after/fire/summary.json) delayed 425–433 ms also rejected all stale commands. Both peers saw the same cues. Cyan finished with 17 loaded and 18 spare in the MP7 after 33 shots across three weapons. Amber finished with 16 and 17 in the MAC-10 after 32 shots. |
| Hide a running Yerevan match, switch preferences in another tab, then return | [Two hidden clients](before/sound/summary.json) emitted four shot cues at gains of 40% and 70%. | [Both hidden clients](after/sound/summary.json) held gain at zero and played no cues, even after unmuting from a different tab. No old shot played on return. The next shot played once at the saved volume. Ambience and steps start disabled. |

Chrome ran muted at the device level. The tests measured the Web Audio graph, sources and cue events in two isolated browser profiles using actual tab visibility changes. [Focus changes](after/focus/summary.json), [simultaneous reloads on return](after/return/summary.json), [touch aim](touch.json), [rapid sequences](rapid.json), [rotation](after/rotate.json) and [42 selections](equipment.json) also passed.

## Timing and release evidence

* Under heavy parallel load, two attempts to press R immediately after return arrived after 298 and 167 ms. The original driver made several browser round trips after the first rendered frame. It now brings the tab forward before reconnecting, focuses the canvas when the frame appears and observes the magazine at the trusted keydown. The 160 ms limit and 500 ms minimum worker hold are unchanged. [Eight trials](rejoin.json) measured 5–21 ms for immediate presses. [Another eight](rejoin-repeat.json) measured 4–27 ms alongside private HTTPS and touch controls. The shortest late worker hold across both runs was 563 ms.
* The first private HTTPS trial under load failed the assertion that the reloading player was still crouching with no page errors. That combined assertion does not isolate which condition failed. The [first repeat](https.json) and [concurrent repeat](https-repeat.json) both confirmed that the interrupted reload left 11 rounds and 24 in reserve. A fresh reload restored 12 and 23. Record individual transitions on each client at the next stress check.
* [Private WSS](wss.json) covered 5v5 and 8v8 rooms, 128 Chrome returns during 544 shots and 16 interrupted reloads during 1,088 shots. All [256 upgrades](loop.json) passed. The [native room](room.json) recorded 36 shots and 1,152 player snapshots.
* [Both teams on 24 maps](worlds.json) passed 384 concealed starts, 3,072 races, 30 bot rooms, 384 pursuits, [364 cover views](cover.json) and 2,211,840 moving visibility samples. There were no wall contacts on fixed visits. The six earlier pursuit contacts remain. Map revisions, server rules and movement speeds are unchanged.
* [Player](player.json) and [internal server](internal-server.json) archives are stored locally under `../ARDA-Verified-4eaf3a9/`. The 3,153 extracted player files match the ZIP. Ports 5080 and 5081 each served 1,253 verified assets. The internal server served 1,248. Two of 320 images changed, and the [13 WAV digests](media.json) are unchanged.
* Phone input is emulated. Physical devices, external play, media distribution approval, hosting, address, access and mail are still pending. No public deployment took place.

## Repeat from the repository root

Use matching extracted builds and clean output folders. Omit the port to verify the recorded evidence offline. Browser runs use Chrome on Windows, Playwright and Python websockets 15.0.1. [Tumbler](../tumbler/README.md) documents the prior controls.

```powershell
$rev='4eaf3a94bb38c63d86151ac96abe4e1380e3c3a0'
python -I -B game/qa/ratchet_check.py --port 5081
node game/qa/firearm_portraits.mjs
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint ratchet
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint ratchet --out .local-check/ratchet-rebuild
$old='.local-check/tumbler-final/player'
$game='.local-check/ratchet-final/player'
$before='game/verification/arda-worlds/tumbler/player.json'
$after='game/verification/arda-worlds/ratchet/player.json'
python -B game/qa/sidestep_rifles.py $old $game .local-check/ratchet-renders --checkpoint ratchet
python -B game/qa/lockback_inputs.py $game --checkpoint ratchet
python -B game/qa/ratchet_catalog.py $game .local-check/ratchet-catalog --receipt $after
python -B game/qa/ratchet_gallery.py .local-check/ratchet-gallery
foreach ($case in 'audio','fire') {
    python -B "game/qa/ratchet_$case.py" $old ".local-check/ratchet-$case-old" --receipt $before --reference
    python -B "game/qa/ratchet_$case.py" $game ".local-check/ratchet-$case-new" --receipt $after
}
```
