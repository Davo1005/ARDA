# WebSocket compression on Coil Market

Open the [Armenian chart](index.html) locally. The buttons switch between 16 and 32 players. All chart values come from the embedded [summary](summary.json). The [raw recording](timing.json.gz) is the original SmartDev measurement on 21 December 2026 with the [Safestop Windows server](https://github.com/Davo1005/ARDA/commit/22519b335e2a5c6f93dea3f9f3f7d5b4eb20e7c5). It contains timings, counts and digests, with no account identifiers, cookies or frame contents.

| Rooms | Compressed seats per 16 | Measured windows | Incoming MiB/s | Mean CPU cores | Shot p95 ms | Sender drift p95 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 15 | 2 | 2.092 | 0.692 | 8.67 | 12.51 |
| 1 | 0 | 2 | 12.269 | 0.299 | 4.18 | 13.48 |
| 2 | 15 | 4 | 4.087 | 2.122 | 42.40 | 27.78 |
| 2 | 0 | 4 | 24.280 | 1.910 | 28.79 | 14.37 |

Compression reduced traffic by about 83% at each load. Mean server CPU and p95 shot delay rose in this sample. The sender and readers shared one loopback event loop. Sender drift varied, and individual two-room compressed windows used 1.51 to 3.20 cores. These short runs cannot isolate the CPU cost of compression or establish hosting capacity.

## Procedure

Each eight-second window used fresh 8v8 rooms. M means 15 sockets negotiated per-message deflate with server context takeover disabled and one used plain frames. P means all 16 used plain frames. One room warmed up in PM order and ran MPPM. Two rooms warmed up in MP order and ran PMMP then MPPM. The totals exclude four warmups. All 3,200 measured shots reached every seat in the correct room in order. A team marker after each window reached only the eight teammates.

Incoming bytes count all client WebSocket traffic including framing. CPU divides process time by wall time. Peak memory uses resident samples taken about every 80 ms. Shot delay begins at command submission and ends at the last confirming state in that room. Drift measures lateness against the planned send schedule. Each p95 uses the nearest rank across all observations for the selected load and mode.

## Offline verification

Run from the repository root with Python 3.10 or later. The first command checks the decompressed recording digest, the schedule, seat and feed invariants, all recomputed summaries, the embedded chart data and the chart template. The optional browser pass uses Playwright and local Chrome with network access disabled. It checks both layouts, button states, keyboard navigation, bars and trial rows.

~~~powershell
python -I -B game/qa/relaybench_pair_verify.py
$env:PYTHONPATH = (Resolve-Path ../browser-tools).Path
python -B game/qa/relaybench_pair_verify.py --browser
~~~

## Optional fresh comparison

Use the same trusted Windows publication with Playwright, Chrome, psutil and websockets 15.0.1. The runner checks the server DLL digest, creates temporary stores for one loopback server and waits at least 62 seconds after verifying the first 16 profiles before starting the second batch. It reuses the Safestop workload at both compression settings. Existing callers retain 15 compressed seats by default.

Choose a new output directory for each replay. It receives raw and summarized JSON. The original chart stays tied to its dated recording.

~~~powershell
$env:PYTHONPATH = '.local-check/roundtrip-final/testlib;' + (Resolve-Path ../browser-tools).Path + ';game/qa'
python -B game/qa/relaybench_pair.py .local-check/safestop-r4 --out .local-check/relaybench/pairs
python -I -B game/qa/relaybench_pair_verify.py --replay .local-check/relaybench/pairs
~~~
