# Breech · ARDA · 21 December 2026

[Compare the first-person views](index.html) · [Four phases of the reload](handoff.webp) · [Before](before/live.webp) · [After](after/live.webp)

The M4A4 and AK-47 now lift on reload. The support hand leaves the handguard, travels with the magazine and returns to its grip. The two models have distinct stock detailing, sight marks and surface finishes. The gloves now have raised padding, stitched seams and team colours at the cuff. Other firearms retain their existing reload movement. These are original illustrations rendered from ARDA meshes. The animation only changes the player's own view.

The [fixed-camera comparison](after/comparison.webp) includes both rifle profiles in Coalclay. We found 124 visible cuts at the edge of the old foreground image. Extra space below the grip keeps the sleeve in frame even when sprint and reload overlap. All 1,122 [new samples](after/checks.json) passed across 17 firearms, both teams, 11 poses and three canvas sizes. The [previous run](before/checks.json) used the same inputs. Both base rifles and [20 finishes](finishes.json) passed timing, cancellation, cached layer reuse and reduced motion.

## Live checks

The [two Harbor clients](after/room.json) agreed on the same 29 network changes as [before](before/room.json). Short swaps can fall between display frames. Both rifles registered a shot during a sprint, held 11/24 after a cancelled reload and returned to 12/23 after a fresh one. Holding fire through the blade switch caused no extra shot. The [knife checks](actions.json) retained all 40 finishes and zero false pulses across 544 quick switches.

[All 24 maps](worlds.json) passed 384 starts, 150 cover checks, 3,072 races, 384 bot pursuits and 2,211,840 visibility samples. Walk, sprint, crouch and knife sprint speeds matched the baseline. All 364 [cover views](cover.json) retained their measured outcomes. Across [68 shot views](after/effects.json), 54 image hashes changed with the art. Three 3× local hits in Salt Archive changed by one effect pixel each. Shot endpoints, effect bounds, rings, hit markers and [96 listener observations](ordinary.json) matched. Ambience and footsteps remain off by default.

[Local HTTPS](https.json) passed both account verification paths and interrupted reloads in Yerevan. [Private load tests](wss.json) covered full 5v5 and 8v8 rooms, 16 interrupted returns during 1,184 shots and 64 Chrome seat returns during another 208 shots. The earlier intermittent HTTP/1.1 handshake failure did not recur. Its cause remains open. Real hosting, external mail, physical devices and [public distribution clearance](media.json) remain outstanding. No public deployment occurred.

## Reproduce

[Player](player.json) and [internal server](internal-server.json) were independently packaged from `56f3baa47ddf108f2e323b5074105bfd9dc2bac0`. The verified local ZIPs and their receipts are under `../ARDA-Verified-56f3baa/`. All 3,144 extracted player files matched. Both running HTTP ports served 1,250 current assets. The internal package served 1,245 assets after film exclusions.

Use Python with assertions. Omit the port for offline verification. Fresh tests require .NET 10 SDK, Chrome, Playwright, Pillow, OpenSSL 3, Python websockets and Node. Keep the original verification.json alongside the ZIP for receipt-bound replays. Use new output paths. A fresh build gets its own receipt.

```powershell
python -I -B game/qa/breech_check.py --port 5081
python -I -B game/qa/verify_web_package.py --commit 56f3baa47ddf108f2e323b5074105bfd9dc2bac0 --checkpoint breech
python -B game/qa/dispatch_stage.py --commit 56f3baa47ddf108f2e323b5074105bfd9dc2bac0 --checkpoint breech --out .local-check/breech-rebuild
$old='.local-check/gauntlet/player'
$game='.local-check/breech/player'
$stage='../ARDA-Verified-56f3baa/internal-server'
python -B game/qa/breech_views.py $old .local-check/previous-views --reference
python -B game/qa/breech_views.py $game .local-check/current-views --compare .local-check/previous-views
python -B game/qa/breech_room.py $old .local-check/previous-room --before --receipt game/verification/arda-worlds/gauntlet/player.json
python -B game/qa/breech_room.py $game .local-check/current-room --receipt game/verification/arda-worlds/breech/player.json
python -B game/qa/breech_finishes.py $game .local-check/current-actions
python -B game/qa/gauntlet_https.py $stage .local-check/game-ui.json --checkpoint breech
python -B game/qa/crossing_wss.py $stage .local-check/control-tls.json --checkpoint breech
python -B game/qa/handback_wss.py $stage .local-check/load-tls.json --checkpoint breech
python -B game/qa/handback_wss.py $stage .local-check/chrome-tls.json --checkpoint breech --browser
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 $game .local-check/breech-moves --candidate-release game/verification/arda-worlds/breech/release.json
python -B game/qa/roundtrip_chase.py .local-check/safestop-final/zip-fresh/game $game .local-check/breech-chase
```
