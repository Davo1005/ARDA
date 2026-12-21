# Parallax · ARDA · 21 December 2026

[Compare scope views](index.html) · [Previous controls](before/comparison.webp) · [Updated controls](after/comparison.webp) · [Rifle handoff](after/paired.webp)

## Independent aim and fire

In a two-player Breakwater room the AWP could stay at 3× after the player released both mouse buttons. The reverse sequence failed to enter 3×. Pointer events reported only the first button down and the last one up. The client now handles individual mouse presses and releases, keeps the non-mouse pointer path and clears aim on cancellation, control loss and swaps.

The [previous](before/room.json) and [current](after/room.json) clients saw identical button sequences. Each trial spent exactly two rounds, from five to three. Releasing right while holding left now returns to 1×, including the subsequent sprint. Pressing right while holding left enters 3×. The opponent kept moving. Switching to the knife and back to M4A4 cleared the scope. The two runs have different live camera timings.

The tests covered WebGL and software rendering, each with and without reduced motion. The four baseline trials covered 635 frames and the four new trials covered 632. The [separate Yerevan test](scope/webgl/result.json) returned to the same seat after interrupting scoped play in all four combinations. These are local Chrome tests. Physical phones, other browser engines and external connections remain unverified.

## First reload

The held view now sends the equipped rifle, team, finish and projection inputs to a module worker. The worker renders the three reload layers off the main thread. It sends pixel buffers back to the requesting sprite. Only one request runs at a time and the latest waiting selection replaces earlier ones. A reload that arrives before the result uses the synchronous renderer. The [cache test](cache.json) checked all 22 base and painted looks, immediate reload, rapid changes, an out-of-date reply, blocked worker creation and a missing worker script. Reduced motion issued no requests.

Medians in milliseconds from [before](before/latency.json) and [after](after/latency.json). Each scale has 12 measurements across the M4A4, AK-47, base finishes and two painted finishes. The harness waited one second after equipping. It measured the foreground draw and submission path in headless Chrome. Whole-match frame rates and GPU completion times are outside this measurement.

| Sprite scale | First reload before | First reload after | Frame interval before | Frame interval after | First equip before | First equip after |
|---|---:|---:|---:|---:|---:|---:|
| 720 | 65.10 | 0.20 | 65.40 | 17.85 | 66.25 | 73.20 |
| 512 | 41.20 | 0.20 | 41.35 | 17.70 | 36.40 | 39.05 |

All 112 paired pixel hashes matched. The slowest of 24 background replies took 226.6 ms. **First equip still stalls** and was slower in this sample. Retest cold starts separately. A fast reload before the worker replies can still pay the full rendering cost.

A separate [cold equip profile](after/equip.json) counted 1,883 of 3,075 non-idle main-thread samples in the studio rasterizer and material finishing pass. The [previous run](before/equip.json) counted 2,085 of 3,246 there. These are sampling profiles across 24 first equips per build. They identify where to investigate next. They do not isolate the cause of the difference in wall time.

## Release checks

* [All 24 maps](worlds.json) passed both teams, 384 starts, 150 cover checks, 3,072 races, 384 pursuits, 30 bot rooms and 2,211,840 visibility samples. Movement speeds and [364 cover views](cover.json) matched Breech.
* The 1,122 firearm poses retained zero cut edges. The 29 network transitions in [a moving two-player rifle test](paired.json) matched. The 68 effect views, 36 ordinary shots and 96 listener observations also matched. Ambience and footsteps stayed silent by default.
* [Private HTTPS](https.json) passed both account verification paths. [Local WSS](wss.json) passed two full 5v5 and 8v8 controls, 16 interrupted returns during 1,136 shots, then 64 Chrome returns during 208 more shots. The historical intermittent threaded connection timeout did not recur. Its cause is still open.
* [Player](player.json) and [internal server](internal-server.json) were independently packaged from `51bc0ed869284712f6d17413d3520dab6602338d`. The ZIPs and receipts are in `../ARDA-Verified-51bc0ed/`. All 3,150 player files matched the ZIP. Both local player ports served all 1,252 assets. The internal build served 1,247 assets. Hosting, URL, mail, access and [media rights](media.json) remain open. No public deployment.

## Reproduce

Run from the repository root. Use Python with assertions. The offline check uses the standard library and tracked fixtures. Omit the port when no local instance is running. Fresh tests use the .NET 10 SDK, Chrome, Playwright, Pillow, OpenSSL, Python websockets and Node. Use fresh output paths. For live room comparisons supply the verification receipt matching the extracted player.

```powershell
python -I -B game/qa/parallax_check.py --port 5081
$revision='51bc0ed869284712f6d17413d3520dab6602338d'
python -I -B game/qa/verify_web_package.py --commit $revision --checkpoint parallax
python -B game/qa/dispatch_stage.py --commit $revision --checkpoint parallax --out .local-check/parallax-rebuild
$old='.local-check/breech/player'
$game='.local-check/parallax/player'
$stage='../ARDA-Verified-51bc0ed/internal-server'
$records='game/verification/arda-worlds'
python -B game/qa/parallax_room.py $old .local-check/previous-aim --before --receipt "$records/breech/player.json"
python -B game/qa/parallax_room.py $game .local-check/current-aim --receipt "$records/parallax/player.json"
python -B game/qa/parallax_latency.py $old .local-check/previous-timing
python -B game/qa/parallax_latency.py $game .local-check/current-timing --compare .local-check/previous-timing
python -B game/qa/parallax_cache.py $game .local-check/reload-cache.json
python -B game/qa/parallax_equip.py $old .local-check/previous-equip.json
python -B game/qa/parallax_equip.py $game .local-check/current-equip.json
python -B game/qa/breech_room.py $game .local-check/current-pair --receipt "$records/parallax/player.json"
python -B game/qa/gauntlet_https.py $stage .local-check/game-ui.json --checkpoint parallax
python -B game/qa/crossing_wss.py $stage .local-check/control-tls.json --checkpoint parallax
python -B game/qa/handback_wss.py $stage .local-check/load-tls.json --checkpoint parallax
python -B game/qa/handback_wss.py $stage .local-check/chrome-tls.json --checkpoint parallax --browser
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 $game .local-check/parallax-moves --candidate-release "$records/parallax/release.json"
python -B game/qa/roundtrip_chase.py .local-check/safestop-final/zip-fresh/game $game .local-check/parallax-chase
```

Repeat both room commands with `--software`, `--reduced` and the two together. The first-person measurements should be run serially on an otherwise idle machine. A rebuild produces a new receipt. Keep private account data outside the repository.
