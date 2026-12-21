# Escapement · December 22, Yerevan

[Compare the four switches on both teams](index.html) · [Player](player.json) · [Internal server](internal-server.json) · [Changes](release.json)

The [26e9bd996542 build](https://github.com/Davo1005/ARDA/commit/26e9bd9965422dbbea7a6fa4ebda79810d24e9ef) prepares the MP5-SD, UMP-45, Galil AR and Tec-9 after the original five items. The worker loads the selected base or finish as needed. It still prepares one item at a time. Changing phase cancels outstanding work. Selecting a weapon early still draws it immediately on the main thread. No change to the mesh, reload animation, server rules, maps or audio.

## Measured effect

In [the previous room](swap-before/summary.json) both players first selected all four weapons after the initial queue finished. All eight needed foreground preparation. In [the new room](swap-after/summary.json) all eight used the correct worker images, with identical pixels. Preparation dropped from 12.6–40.5 ms to at most 0.1 ms in these trials. A measured zero is below the timer resolution. This covers HeldDeviceView.frame only. Input, network, world drawing and display latency are separate. Each observer saw the correct shot, ammunition and equipped finish.

| First draw after preparation | [Five queued](oldmatrix.json) | [Nine queued](preload.json) |
|---|---:|---:|
| MP5-SD | 30.75 ms | 0.25 ms |
| UMP-45 | 27.55 ms | 0.10 ms |
| Galil AR | 27.80 ms | 0.15 ms |
| Tec-9 | 18.65 ms | 0.15 ms |

These are medians of eight browser samples per weapon, including drawing, with both team colors, two sizes and two finishes. They were taken during other tests. The complete background queue took longer, with medians of 289 and 679 ms respectively. The [cold reference](matrix.json) remains relevant for immediate switches and blocked workers. [Cancellation and fallback](race.json) preserved pixels. All [160 painted surfaces](palette.json) matched across the four slots. When the MP5-SD finish module was blocked for the worker, that job returned no image and the other three still succeeded.

## Reload investigation

The previous 152 ms gap prompted 14 Chrome trials measuring 4,220 intervals within interrupted and full reloads. Each trial checks a private pair with both teams. Each report includes the raw animation callback times, the instrumented draw, the actual weapon draw and browser long tasks. The frame timestamp is the browser callback timestamp. It does not measure physical display presentation.

| Conditions | Older build and maximum gap | Newer build and maximum gap |
|---|---|---|
| Separate rooms | [Anchor 23.9 ms](traces/quiet-anchor/summary.json) | [Bridle 22.2 ms](traces/quiet-bridle/summary.json) |
| Alongside map QA | [Anchor 24.0 ms](traces/routes-anchor/summary.json) | [Bridle 21.7 ms](traces/routes-bridle/summary.json) |
| Simultaneous rooms | [Anchor 20.0 ms](traces/parallel-anchor/summary.json) | [Bridle 19.7 ms](traces/parallel-bridle/summary.json) |
| Simultaneous, midpoint capture only | [Anchor 19.6 ms](traces/paired-anchor/summary.json) | [Bridle 19.7 ms](traces/paired-bridle/summary.json) |
| Multiple additional browser tests | [Anchor 123.4 ms](traces/crowded-anchor/summary.json) | [Bridle 165.5 ms](traces/crowded-bridle/summary.json) |
| Later concurrent tests | [Bridle 148.2 ms](traces/legacy/summary.json) | [Escapement 130.7 ms](traces/current/summary.json) |

[First candidate pass](traces/candidate/summary.json) peaked at 19.8 ms. [Isolated replay](traces/solo/summary.json) peaked at 22.5 ms. Eight gaps exceeded 50 ms across the two most heavily loaded pairs. Each overlapped a long animation frame with no reported script duration and no overlapping long task. One occurred before any image capture during the reload. The older game also exhibits stalls without separated magazines. The measurements do not isolate GPU, compositor or OS scheduling. Test on physical devices before promising a frame rate. The first-switch improvement addresses a separately reproduced cost.

## Release checks

* [All 24 worlds](worlds.json) and the [Bridle repeat](ref-worlds.json) preserved exposure, cover, sight, pace and bot results. Both teams completed 384 starts and 2,368 bot visits without a fixed-route wall contact. Six pursuit contacts remain.
* [17 firearms](rooms.json) and [68 returns](handoff.json) passed. The [six full 8v8 runs](wss.json) each accepted 576 shots. Five modes, 21 slots, 210 finishes, the scope, trigger, saved sound choices and default silence passed. The [1,122 framing samples](edges/checks.json) and [reload poses](poses/summary.json) match the previous game.
* Both packages were checked locally. The build machine keeps them in `../ARDA-Verified-26e9bd9/`. Keep the internal server private. The previous player is still at `.local-check/bridle-final/live`. Retain the profile when switching between idle instances. External hosting, domain, storage, production mail, access and distribution clearance remain open.

From the repository root, run the first command for stored checks and the second against the active local game. Use a fresh output path for browser trials. These require Chrome, Playwright and the verified extraction.

```powershell
python -I -B game/qa/escapement_check.py
python -I -B game/qa/escapement_check.py --port 5081
$game = ".local-check/escapement-final/player"
$proof = "game/verification/arda-worlds/escapement"
python -B game/qa/escapement.py $game .local-check/replay-frames --receipt "$proof/player.json" --travel
python -B game/qa/escapement_swap.py $game .local-check/replay-swaps --receipt "$proof/player.json"
python -B game/qa/escapement_palette.py $game "$proof/skins.json" .local-check/replay-paints.json
python -B game/qa/quickdraw_matrix.py $game .local-check/replay-cold
python -B game/qa/quickdraw_matrix.py $game .local-check/replay-ready --prepared --expanded --compare .local-check/replay-cold
python -B game/qa/quickdraw_cache.py $game .local-check/replay-cache.json --expanded
```

Use `--reference` on the frame trial only for the Anchor player, and on the swap trial for Bridle. Use the corresponding receipts. For a new machine follow [START-HERE](../../../../context/START-HERE.md).
