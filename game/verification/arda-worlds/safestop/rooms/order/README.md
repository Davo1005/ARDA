# Two-room comparison in reverse order

Two local publications ran side by side. Only one received game traffic at a time. **Safestop R4 ran first**, followed by Continuity R3. Repeating that pair in alternating order gave each build four eight-second windows and the same average position in the sequence. The R4 server DLL matched Safestop R3. Each server used its own disposable stores and 32 independently verified local profiles.

| Build | CPU ms/s | Median window CPU ms/s | Peak MiB | Received MiB/s | States per client | Update p95 ms | Shot p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Safestop R4 | 3137.57 | 3027.56 | 155.85 | 4.2165 | 349–353 | 60.8 | 35.0 |
| Continuity R3 | 3192.78 | 3106.32 | 162.92 | 4.1762 | 348–353 | 60.9 | 34.8 |

**The repeat did not reproduce a CPU increase specific to Safestop.** R4 averaged 1.7% less server CPU time than Continuity, inside the variation between windows. Both servers used more than three logical cores on average. The first two windows were the most expensive on both builds. The earlier difference cannot establish a timestamp cost by itself. Repeat for longer intervals on the intended host before choosing the number of simultaneous rooms.

Each window used two simultaneous Coil Market rooms. Each room had eight players per side, 15 compressed connections and one plain connection. The same [movement, fire, reload and beacon checks](../README.md) ran in every window. All 2,560 accepted shots reached every observer of their respective matches in order.

CPU is server process time per second, where 1,000 ms/s is one logical core on average. The peak is the largest working set sample recorded during the measured windows. Received bytes include WebSocket framing. Shot p95 measures time from a client's send to the final confirming state among 16 peers. Update p95 includes periodic and event-driven states. These figures include local scheduling effects. They do not establish public hosting capacity.

## Individual windows

| Order | Build | CPU ms/s | Peak MiB | Received MiB/s | Shot p95 ms |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | Safestop R4 | 3712.04 | 155.85 | 4.2291 | 33.1 |
| 2 | Continuity R3 | 3720.65 | 154.3 | 4.1755 | 34.7 |
| 3 | Continuity R3 | 3228.37 | 162.92 | 4.1883 | 37.6 |
| 4 | Safestop R4 | 2998.27 | 148.77 | 4.2158 | 28.3 |
| 5 | Continuity R3 | 2984.26 | 151 | 4.1624 | 37.9 |
| 6 | Safestop R4 | 2783.25 | 153.96 | 4.224 | 36.6 |
| 7 | Safestop R4 | 3056.84 | 144.98 | 4.1972 | 40.2 |
| 8 | Continuity R3 | 2837.89 | 153.57 | 4.1785 | 28.6 |

## Reproduce

Run from the repository root. The offline verifier rechecks the recorded order, traffic, timing and gameplay counters, then recomputes the report from `samples.json.gz`. It uses standard Python and the adjacent room verifier.

```powershell
python -I -B game/qa/safestop_order_verify.py
```

For fresh captures use trusted Windows packages, Playwright, Chrome, psutil and websockets 15.0.1. The runner alternates profile registration between private servers in batches of 16 and waits at least 62 seconds from the first verified profile on each before starting its second batch. All registration finishes before the timed windows. The following commands keep the replay separate from the archive.

```powershell
$env:PYTHONPATH = '.local-check/roundtrip-final/testlib;' + (Resolve-Path ../browser-tools).Path + ';game/qa'
python -B game/qa/safestop_order.py .local-check/safestop-r4 .local-check/continuity-r3
python -I -B game/qa/safestop_order_verify.py pack --archive .local-check/safestop-final/rooms/order/replay
```
