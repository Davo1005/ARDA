# Safestop · simultaneous 8v8 rooms

The timed builds were **Continuity R3**, **Safestop R1** and **Safestop R3**. Each build ran on a separate, isolated Windows loopback server with 32 throwaway verified profiles. Four eight-second windows tested one room, two rooms, two rooms and one room, in that order. Each window opened fresh 8v8 Casual matches on Coil Market.

## Results

| Build | Rooms | Server CPU ms/s | Peak MiB | Received MiB/s | States per seat | Update gap p95 ms | Shot to shooter p95 ms | Shot to last peer p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Continuity R3 | 1 | 532.94 | 142.39 | 2.1002 | 351–353 | 61.6 | 9.0 | 10.3 |
| Continuity R3 | 2 | 995.61 | 155.23 | 4.1996 | 349–353 | 61.4 | 8.2 | 8.9 |
| Safestop R1 | 1 | 331.6 | 143.15 | 2.1057 | 352 | 61.3 | 4.2 | 4.2 |
| Safestop R1 | 2 | 2437.35 | 165.25 | 4.2139 | 351–352 | 62.0 | 27.5 | 29.7 |
| Safestop R3 | 1 | 1107.79 | 157.41 | 2.0927 | 346–352 | 61.8 | 14.2 | 15.0 |
| Safestop R3 | 2 | 2955.1 | 160.43 | 4.1871 | 346–353 | 62.4 | 31.9 | 33.5 |

Every room advanced for eight seconds. Each player moved, jumped, crouched, sprinted, fired eight shots toward the edge, reloaded and fired twice more. Every observer in that room received all 160 accepted shots in matching order. All 16 magazines ended at 10 loaded and 16 reserve. There were no bots. Both concurrent rooms kept distinct match identities and rosters. A team beacon sent after each window appeared on exactly eight same-team feeds.

**Safestop used more CPU with two rooms.** R1 overlapped local bot and native game tests. Its two windows measured 3,213 and 1,663 CPU ms/s. The team paused those tests for R3, which still measured 3,063 and 2,847 CPU ms/s. The longest wait for all peers to see a shot was 51.9 ms on R3 compared with 14.7 ms on Continuity. Profile the server under sustained load, repeat with the builds in reversed order and check the intended host before setting a room limit.

Each Safestop run echoed the latest server timestamp on all 5,856 movement, jump and fire commands. Movement refreshed every 160 ms. Compared with Continuity, incoming traffic in the two-room R3 windows was 0.30% lower, with slightly fewer updates received. Outgoing command JSON went from 0.0219 to 0.0261 MiB/s. Every client saw eight seconds of room clock progress in each R3 window.

## How to read the measurements

- Each row combines two windows. Server CPU is process time divided by elapsed time. A value of 1,000 ms/s uses one logical core on average. Working set is the highest resident sample taken about every 80 ms during those windows. It includes the live process and its stores. The client and registration browser are excluded.
- Each room negotiated per-message compression on 15 sockets. The last socket deliberately used plain frames. Incoming bytes are summed at the clients' WebSocket transport callbacks. Counts include framing and exclude setup, TCP/IP and TLS. Command bytes count uncompressed outbound JSON only.
- Shot timings run from command submission to the first confirming state at the shooter's socket or the last of all 16 sockets. Update gaps include event broadcasts and periodic updates. Browser rendering and public latency are outside these measurements. The same Python event loop drives clients and reads frames. Identical incoming byte strings share one decode. The report includes submission drift and nearest-rank p95 values.
- The windows are short. CPU cost varied across runs between consecutive windows. These numbers describe a local sample and cannot establish production capacity or isolate the CPU cost of adding timestamps.

## Reproduce

From the repository root, use Python 3.10 or later. The standard-library verifier recalculates `report.json` from `samples.json.gz`, including counts, latency distributions, traffic and memory. The capture stores no profile IDs, session cookies or frame contents.

```powershell
python -I -B game/qa/safestop_rooms_verify.py
```

For fresh captures, use trusted Windows packages with Playwright for Python, Chrome, psutil and websockets 15.0.1. Each run starts its own loopback server with temporary databases. Start the builds sequentially. Each run waits until at least 62 seconds after its first verified profile before registering the next group of 16. The first two builds run their initial one-room window during this pause. R3 registers both batches before sampling to keep all four windows together. This respects the local 20-per-minute limit on each identity write endpoint. Registration takes place outside measured windows. Allow about two minutes per build.

```powershell
$env:PYTHONPATH = '.local-check/roundtrip-final/testlib;' + (Resolve-Path ../browser-tools).Path + ';game/qa'
python -B game/qa/safestop_rooms.py .local-check/continuity-r3 before
python -B game/qa/safestop_rooms.py .local-check/safestop-r1 after
python -B game/qa/safestop_rooms.py .local-check/safestop-r3 repeat
python -I -B game/qa/safestop_rooms_verify.py pack --archive .local-check/safestop-final/rooms/replay
```

The optional `--single` switch starts just one 16-player window and writes `single.json` for a quick regression check. It does not replace the four-window capture.
