# ARDA · First weapon draw

[Compare both teams in the match](index.html) · [Before](before/comparison.webp) · [After](after/comparison.webp) · [Moving fire](after/paired.webp) · [3× aim](after/aim.webp)

The client prepares M4A4, Chroma Crescent, Five-SeveN, AK-47 and AWP images in the background while waiting for a match. Joining a game already in progress skips the active slot. The first draw always has a synchronous path. A late result cannot replace a drawn image. A separate worker handles rifle reloads. No changes to weapon designs, balance, map data, server code or sound preferences.

## What changed in Chrome

First submission times include foreground preparation and the canvas draw call. Frame presentation, network latency and background preparation are separate measurements. Compare [Parallax](before/matrix.json), [Quickdraw](after/matrix.json) and [the waiting-room path](preload.json). The measurements use a single Windows machine and Chrome 159. Each scale covers both teams with base art and a painted finish.

| Viewport | Set | Samples | Earlier median | New median without preparation | With preparation |
|---|---|---:|---:|---:|---:|
| 1280 × 720 | All slots | 84 | 35.35 ms | 25.25 ms | — |
| 640 × 360 | All slots | 84 | 22.60 ms | 15.85 ms | — |
| 1280 × 720 | Five common slots | 20 | 51.10 ms | 30.60 ms | 0.10 ms |
| 640 × 360 | Five common slots | 20 | 29.85 ms | 23.45 ms | 0.10 ms |

The rasterizer skips empty spans in wide triangles and pads depth samples at the edges. 148 of 168 individual draws were faster. Some first draws still exceeded a frame budget, including a painted Galil AR at 82.1 ms and the compact R8 at 57.7 ms. Preparing all five views took 218.3–348.3 ms in the background. The scheduling call took 2.55 ms median. All 40 prepared selections used the transferred pixels. The worker shuts down when the queue empties, play changes phase or the player leaves.

[210 finishes](after/skins.json) retained every portrait and both teams’ foreground pixels at both sizes. The 1,050 images, 336 first and settled poses and 168 repeated selections matched. [Cancellation and fallback tests](race.json) covered leaving during preparation, changing teams, drawing before a response, blocking workers and a missing module.

## Returning to a game

The [earlier](before/rejoin.json) and [current](after/rejoin.json) captures use a real two-player Harbor match with 160 ms added to incoming messages. Each team tested an immediate reload and a reload after one second with each rifle. The immediate test withheld the worker response until the knife was visible. All 40 source images matched. The peer saw the same ammunition, the held seat and round survived, and each reload completed only once. The loaded run recorded a 64.9 ms median first split draw with the delayed worker, versus 0.1 ms after one second. The concurrent run's first equip median was 116.4 ms against an earlier 90.15 ms. An [isolated repeat](after/repeat.json) measured 78.4 ms for the first equip, 43.65 ms for the forced fallback and 0.1 ms with time to prepare. The [repeat captures](after/repeat.webp) again matched all 40 source images. The first active weapon still causes a visible pause on direct entry.

[Reload tests](latency.json) covered 112 reference images and both motion settings. [Scope](aim.json) restored 1× correctly in the overlapping mouse test. Both renderers passed scope, return and weapon switch checks.

## Release checks

* [24 maps](worlds.json) passed both teams, 384 starts, 3,072 races, 150 cover checks, 384 pursuits, 30 bot rooms and 2,211,840 visibility samples. All [364 cover views](cover.json) and the movement speeds matched. Six previously recorded pursuit contacts remain in the comparison.
* [Results](ordinary.json) matched for 68 effect views, 36 ordinary shots and 96 listener observations. Ambience and footsteps remain silent by default. [Moving rifles](paired.json) matched 29 network transitions.
* [Private HTTPS](https.json) passed both verification paths. [WSS](wss.json) includes successful 5v5 and 8v8 controls, 16 interrupted returns during 1,152 shots and 64 Chrome returns during 224 more shots. Two additional concurrent attempts timed out waiting for the threaded HTTP/1.1 handshake, once in crossing_wss.py and once in handback_wss.py. Each unchanged rerun passed. The cause remains open. Record client and server upgrade timings under load before freeze.
* [Player](player.json) and [internal server](internal-server.json) were packaged independently from `6dead67f26f24d71c833ed20d7376485d3d2e66f`. ZIPs and receipts are in `../ARDA-Verified-6dead67/`. All 3,153 extracted player files matched. Each loopback port served all 1,253 client assets. The internal server served 1,248. [Media digests](media.json) are unchanged. Hosting, URL, mail, access and distribution clearance remain open. No public deployment.

## Reproduce

Run from the repository root. Use Python with assertions. The offline check uses the standard library and tracked fixtures. Omit the port when no local instance is running. Fresh tests use the .NET 10 SDK, Chrome, Playwright, Pillow, OpenSSL, Python websockets and Node. Use fresh output paths. For live room comparisons supply the verification receipt matching the extracted player.

```powershell
python -I -B game/qa/quickdraw_check.py --port 5081
$revision='6dead67f26f24d71c833ed20d7376485d3d2e66f'
python -I -B game/qa/verify_web_package.py --commit $revision --checkpoint quickdraw
python -B game/qa/dispatch_stage.py --commit $revision --checkpoint quickdraw --out .local-check/quickdraw-rebuild
$old='.local-check/parallax/player'
$game='.local-check/quickdraw/player'
$stage='../ARDA-Verified-6dead67/internal-server'
$records='game/verification/arda-worlds'
python -B game/qa/quickdraw_matrix.py $old .local-check/reference
python -B game/qa/quickdraw_matrix.py $game .local-check/cold --compare .local-check/reference
python -B game/qa/quickdraw_matrix.py $game .local-check/ready --compare .local-check/reference --prepared
python -B game/qa/quickdraw_matrix.py $old .local-check/past-art --finishes
python -B game/qa/quickdraw_matrix.py $game .local-check/new-art --finishes --compare .local-check/past-art
python -B game/qa/quickdraw_cache.py $game .local-check/worker-check.json
python -B game/qa/quickdraw_rejoin.py $old .local-check/pre-join --receipt "$records/parallax/player.json"
python -B game/qa/quickdraw_rejoin.py $game .local-check/new-join --receipt "$records/quickdraw/player.json"
python -B game/qa/parallax_room.py $game .local-check/current-aim --receipt "$records/quickdraw/player.json"
python -B game/qa/parallax_latency.py .local-check/breech/player .local-check/previous-timing
python -B game/qa/parallax_latency.py $game .local-check/current-timing --compare .local-check/previous-timing
python -B game/qa/parallax_cache.py $game .local-check/reload-cache.json
python -B game/qa/breech_room.py $game .local-check/current-pair --receipt "$records/quickdraw/player.json"
python -B game/qa/gauntlet_https.py $stage .local-check/game-ui.json --checkpoint quickdraw
python -B game/qa/crossing_wss.py $stage .local-check/control-tls.json --checkpoint quickdraw
python -B game/qa/handback_wss.py $stage .local-check/load-tls.json --checkpoint quickdraw
python -B game/qa/handback_wss.py $stage .local-check/chrome-tls.json --checkpoint quickdraw --browser
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 $game .local-check/quickdraw-moves --candidate-release "$records/quickdraw/release.json"
python -B game/qa/roundtrip_chase.py .local-check/safestop-final/zip-fresh/game $game .local-check/quickdraw-chase
```

The first-person measurements should be run serially on an otherwise idle machine. A rebuild produces a new receipt. Keep private account data outside the repository.
