# ARDA · Galil AR, R8 Revolver and multiplayer checks

[Open the comparison](index.html) · [Galil AR](gallery/galil-ar-base.webp) · [R8 Revolver](gallery/r8-revolver-base.webp) · [Rain Tapir](gallery/galil-ar-rain-tapir.webp) · [Orrery Dial](gallery/r8-revolver-orrery-dial.webp)

## First-person view and inventory

The Galil AR has a vented olive handguard, textured shoulder pad, raised optic rings and a small reflection in the glass. The R8 has a contoured rear frame, separate brushed and polished metal surfaces on the cylinder, walnut grain and bright rear sight dots. The existing artwork remains visible on both models.

The [paired captures](art.json) use the same camera at the fruit cart in Gyumri. Screen coverage grew 0.30% on the R8 and 0.86% on the Galil. The projected muzzle locations were identical. The base models have 1,179 and 1,371 faces respectively. All 187 firearm portraits passed geometry, coverage and distinctness checks. The old M4A4 and AK-47 icons were out of date. Regenerating the HUD images updated those two icons and the two revised weapons.

[All 210 finishes](skins.json) were checked in the inventory and in both teams at two sizes. Exactly 100 of 1,050 hashes changed, covering five images for each of the 20 revised finishes. The other 950 matched Quickdraw. The [1,122 pose checks](edges.json) found no clipped edges. The [movement checks](motion.json) and [40 firing observations](traces.json) matched the prior build.

[First draw](matrix.json) medians for all 21 slots in Chrome were 25.05 ms at 1280 × 720 and 16.25 ms at 640 × 360. The five views [prepared during matchmaking](preload.json) took 0.10 and 0.15 ms median to submit. The first full-size Rain Tapir draw reached 79.1 ms. Direct joins still need work. Preserve the results on a worker failure and test the active weapon separately from background swaps.

## Locating the timeout

The old two-player Python check started a blocking TLS reader before sending the WebSocket request. The [controlled comparison](compare.json) repeated player entry and explicit exit on an unchanged Quickdraw server. Only loopback connections, temporary profiles and a test certificate were used. The server timings are relative to TCP acceptance. Client timings start at the connection attempt.

| Client on the same package | Welcomes | Median successful upgrade | Observation |
|---|---:|---:|---|
| Original threaded | 59 | 3.709 ms | Attempt 60 timed out |
| First read after first send | 256 | 3.724 ms | All endpoints reached |
| Single asyncio loop | 256 | 3.062 ms | All endpoints reached |

On attempt 60, TLS completed in 1.778 ms. The reader started at 1.994 ms and the write returned at 2.061 ms. The server recorded the connection and TLS negotiation but no HTTP endpoint entry before disconnection about eight seconds later.

An independent held-seat experiment [counted forwarded bytes](counters.json) without retaining payloads. During one failed return the TLS session ticket overlapped the first write. No further bytes were recorded as forwarded to the server after the two handshake records. The 19 successful returns each forwarded another 1,241 bytes. These timings localize the reproduced failure to the threaded test path. They cannot identify the exact lower-level cause or estimate its frequency in browser play.

The two-player QA flow now uses the same asyncio transport as the full rooms. Both reads and writes run on that loop. The eight-second connection limit, six-second welcome limit, origin, certificate and session checks are unchanged. An [independent run on the new package](loop.json) passed 256 of 256 fresh upgrades, with a median of 5.526 ms and a maximum of 16.71 ms during parallel tests.

## Release checks

* The updated harness passed two full 5v5 and 8v8 controls on [each](baseline.json) [package](wss.json). On Turnstile, 16 interrupted returns overlapped 1,152 shots and 128 Chrome returns overlapped 464 more. Both Chrome trials retained the round and rotated the seat proof. [Private HTTPS](https.json) passed link and code verification. Real hosting and two external players remain untested.
* [Rifle returns](after/rejoin.webp) passed both teams with 160 ms added to incoming messages, including an immediate reload and a late response on the knife. [Moving fire](after/paired.webp) and [3× scope exits](after/aim.webp) passed. All 112 rifle reload images matched.
* [24 maps](worlds.json) passed 384 starts, 3,840 jumps, 1,920 ramps, 3,072 races, 150 cover checks, 30 bot rooms, 384 pursuits and 2,211,840 moving visibility samples. Six prior pursuit contacts remain recorded. All [364 cover views](cover.json) and movement speeds matched. The five lobby modes passed. [Sound and effects](ordinary.json) retained 68 views, 36 ordinary shots and 96 listener observations. Steps and ambience remain off by default.
* The [player](player.json) and [internal server](internal-server.json) came from `d51b5e2229e55d4064d0e99e5c7a734f7113296c`. The two verified ZIPs and receipts are under `../ARDA-Verified-d51b5e2/`. All 3,153 extracted player files matched. Both loopback ports served all 1,253 matching assets. The internal package served 1,248. [Media](media.json) changed only for the four HUD icons. Hosting, mail, URL, access and distribution approval remain open. No public deployment.

## Reproduce

From the repository root, use Python 3.10 or newer with assertions. The tracked check uses the standard library. Omit the port for offline use. New captures require the .NET 10 SDK, Chrome, Playwright, Python websockets 15, Pillow, OpenSSL and Node 22.6 or newer. The paths below assume both player ZIPs are extracted, the internal ZIP and matching receipt are together and the output paths are new.

```powershell
python -I -B game/qa/turnstile_check.py --port 5081
node game/qa/firearm_portraits.mjs
$rev='d51b5e2229e55d4064d0e99e5c7a734f7113296c'
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint turnstile
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint turnstile --out .local-check/turnstile-rebuild
$old='.local-check/quickdraw/player'
$game='.local-check/turnstile/player'
$server='../ARDA-Verified-d51b5e2/internal-server'
$receipts='game/verification/arda-worlds/turnstile'
python -B game/qa/turnstile_art.py $old $game .local-check/paired-art
python -B game/qa/quickdraw_matrix.py $game .local-check/draw
python -B game/qa/quickdraw_matrix.py $game .local-check/prepared --prepared --compare .local-check/draw
python -B game/qa/quickdraw_matrix.py $game .local-check/paints --finishes
python -B game/qa/quickdraw_cache.py $game .local-check/races.json
python -B game/qa/turnstile_wss.py $server .local-check/loop.json --checkpoint turnstile
python -B game/qa/turnstile_wss.py ../ARDA-Verified-6dead67/internal-server .local-check/trace.json --diagnose --checkpoint quickdraw
python -B game/qa/crossing_wss.py $server .local-check/controls.json --checkpoint turnstile
python -B game/qa/handback_wss.py $server .local-check/interrupt.json --checkpoint turnstile
python -B game/qa/handback_wss.py $server .local-check/browser.json --browser --checkpoint turnstile
python -B game/qa/gauntlet_https.py $server .local-check/https.json --checkpoint turnstile
python -B game/qa/quickdraw_rejoin.py $game .local-check/delay --receipt "$receipts/player.json"
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 $game .local-check/turnstile-moves --candidate-release "$receipts/release.json"
python -B game/qa/roundtrip_chase.py .local-check/safestop-final/zip-fresh/game $game .local-check/turnstile-chase
```

The optional diagnostic runs the old threaded client until its first observed timeout or the trial limit. New runs can finish without a timeout. The two ordered controls must complete without retries. The [previous test instructions](../quickdraw/README.md) cover additional scope and reload replays. Keep all test account data outside Git.
