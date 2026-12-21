# ARDA · Gauntlet

[Compare all 21 slots](index.html) · [Four blade comparisons](after/comparison.webp) · [Grip and swing](after/poses.webp) · [40 finishes](after/finishes.webp)

## First-person view

The old view enlarged the low-detail avatar hand. Switching away from a rifle also removed the glove. [HeldBlade](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/held-blade.js) now uses the firearm studio for the four Chroma shapes. The hand closes around the grip with separate fingers and thumb. The cuff carries team colors. The close-up preserves the original painted panels, adds beveled steel faces and follows the hand through a strike. Inventory art, player silhouettes in the world, equipment IDs, reach and damage are unchanged.

Drawing a knife takes 145 ms on screen. A strike interrupts the draw immediately. Reduced motion skips the draw. All 21 equipped items fit in the bounded hand cache at one resolution. The [updated handling fixture](../../../qa/stride_handling.py) initially failed because a knife just drawn was compared with an idle knife. It now compares two simultaneous draw poses with and without an interrupted reload and checks the settled image separately.

- [Earlier](before/checks.json) and [updated](after/checks.json) first-person replays cover 384 matched cases on a fixed Coalclay camera. All four resolutions kept the center clear, the sleeve at the screen edge and the grip covered. At 960 × 540 the four idle views occupy 5.6–6.2% of the screen. The two teams have visually distinct sleeves. Chrome replayed scripted movement and attack states.
- [Previous](before/actions.json) and [updated](after/actions.json) rapid switches cover both teams and motion settings. A firearm shot arriving with a knife switch produced a spurious reticle ring in all 544 cases. The updated view produced zero. All 544 subsequent genuine strikes still registered. At 640 × 360 the four resting blade images changed while all 17 firearm pixel hashes matched. All 40 existing finishes rendered distinctly within their families.
- [Chrome room captures](weapons.json) cover 17 firearms and 34 paired states. The gallery compares them with the historical pre-Gunmetal frames. [Motion](motion.json), [612 peer launches](rig.json), [ordinary effects and cues](ordinary.json), [40 trace observations](traces.json), [364 cover views](cover.json) and [five lobby modes](matches.json) passed. Ranked reached waiting with two players.
- [Native checks](worlds.json) on both teams across 24 maps covered 384 starts, 150 cover checks, 3,072 races, 384 bot pursuits, 30 bot rounds and 2,211,840 moving visibility samples. The longest brief wall contact was 0.45 s. Speeds and map revisions matched Handback.

## Private connectivity

[Handback](before/https.json) and [Gauntlet](after/https.json) each ran the browser UI against the matching extracted internal archive. Two Chrome profiles used code and link verification through a disposable local mailbox, signed in afresh, created and joined a Yerevan game, crouched, fired and refreshed mid-reload. Each regained its original seat with a rotated proof. Both retained 11 loaded and 24 in reserve, then completed a fresh reload to 12 and 23. Both kept the same round, cleared crouch and produced no duplicate cues. Steps and ambience stayed silent by default.

[Load checks](wss.json) covered four runs with 16 interrupted reloads during 1,216 shots in a concurrent 8v8 room. Another Chrome run restored 64 seats and paired both players through matchmaking while an 8v8 room fired 224 shots. Two controls passed full 5v5 and 8v8. The earlier intermittent threaded handshake timeout did not recur. Its cause is still open. These are local trials. Real hosting, mail, external clients, physical devices and [distribution clearance](media.json) remain outstanding. No deployment occurred.

## Reproduce

[Player](player.json) and [internal server](internal-server.json) were independently packaged from `074d2be3c5f1847688c1bea824ae586415da8ac1`. The verified local ZIPs and their receipts are under `../ARDA-Verified-074d2be/`. All 3,144 extracted player files matched. Both running HTTP ports served 1,250 current assets. The internal package served 1,245 assets after film exclusions.

Use Python with assertions. Omit the port for offline verification. Fresh tests require .NET 10 SDK, Chrome, Playwright, Pillow, OpenSSL 3, Python websockets and Node. Keep the original verification.json alongside the ZIP for receipt-bound replays. Use new output paths. A fresh build gets its own receipt.

```powershell
python -I -B game/qa/gauntlet_check.py --port 5081
python -I -B game/qa/verify_web_package.py --commit 074d2be3c5f1847688c1bea824ae586415da8ac1 --checkpoint gauntlet
python -B game/qa/dispatch_stage.py --commit 074d2be3c5f1847688c1bea824ae586415da8ac1 --checkpoint gauntlet --out .local-check/gauntlet-rebuild
$old='.local-check/handback-final/player'
$game='.local-check/gauntlet/player'
$stage='../ARDA-Verified-074d2be/internal-server'
python -B game/qa/gauntlet_views.py $old .local-check/previous-views --reference
python -B game/qa/gauntlet_views.py $game .local-check/current-views --compare .local-check/previous-views
python -B game/qa/gauntlet_finishes.py $old .local-check/previous-actions --before
python -B game/qa/gauntlet_finishes.py $game .local-check/current-actions
python -B game/qa/gauntlet_https.py $stage .local-check/game-ui.json --checkpoint gauntlet
python -B game/qa/crossing_wss.py $stage .local-check/control-tls.json --checkpoint gauntlet
python -B game/qa/handback_wss.py $stage .local-check/load-tls.json --checkpoint gauntlet
python -B game/qa/handback_wss.py $stage .local-check/chrome-tls.json --checkpoint gauntlet --browser
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 $game .local-check/gauntlet-moves --candidate-release game/verification/arda-worlds/gauntlet/release.json
python -B game/qa/roundtrip_chase.py .local-check/safestop-final/zip-fresh/game $game .local-check/gauntlet-chase
```
