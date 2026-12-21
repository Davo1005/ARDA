# ARDA · 21 December 2026 · Multiplayer checks on the private ZIP

[Compare browser captures](index.html) · [Full rounds](matches/README.md) · [Short bursts](pairs/README.md) · [Player queues](queue/README.md) · [Map replay](routes.json)

The [Safestop archive](../safestop/distribution/README.md) remained unchanged. Its playable source is [004126bc7](https://github.com/Davo1005/ARDA/commit/004126bc74cd9cf065c782a6dec182c9cc11d514). This checkpoint adds tests and measurements. All live sessions here ran on disposable local servers. External WSS latency, real hosting capacity, mail delivery, and distribution clearance remain open in [the release plan](../../../../tasks/engineering/release-dec24.md).

## What a player experienced

Two full Chrome game pages and 14 independent Chrome WebSocket observers joined an 8v8 Casual game. All 16 connections negotiated compression. Both builds used the same gestures, including a 1.15 second pause in incoming delivery to the shooter. This reproduces a delay in the browser after frames arrive. It does not emulate physical packet loss.

| During and after a pause | [Continuity](browser/before/record.json) | [Safestop](browser/after/record.json) |
| --- | ---: | ---: |
| States released together | 24 | 24 |
| Sprint still held at the peer after the pause | Yes | No |
| Extra shots in the first 750 ms after delivery resumed | 3 | 0 |
| Readers that saw a reserved seat during reload | 14 / 14 | 14 / 14 |
| Final magazine after returning and reloading again | 12 | 12 |

The operator reloaded the page at the start of a magazine change. The same team, partial magazine and reserve remained on return. The interruption cancelled the action. All 14 observers saw the same ordered shot progression and the final magazine and reserve. The other game page recorded the shooter's state. Screenshots show the shooter's screen, which can lag behind those readings. No account or session data is included.

## How much traffic the server handled

* The [paired short trials](pairs/index.html) confirmed all 3,200 measured shots. Two 8v8 rooms received 4.09 MiB/s with 15 compressed connections in each room and 24.28 MiB/s without compression. Peak bursts also increased server CPU and sender drift in some windows.
* The [longer trials](matches/report.json) used the extracted archive. Four pairs of simultaneous 90 s rounds delivered all 3,072 shots, with both teams represented and eight clean rematches. At this lower firing rate the corresponding totals were 2.36 and 14.17 MiB/s. Measured mean CPU was 0.69 and 0.33 logical cores. Keep the current compression policy while checking host capacity. These tests exercise one map and one mode under local load.
* The [controlled queue test](queue/report.json) confirmed that an unread periodic state can be replaced until a non-periodic event arrives. Saturating one simulated reader preserved its accepted prefix and left 31 other readers unaffected. The synthetic wrapper cost alone does not justify a buffer pool or a larger queue.

## Movement and bots

We ran native checks against the server DLL extracted from the exact archive. The development and archive DLLs have distinct build digests. All 24 maps matched their recorded versions, two teams and 16 starts per map. Results matched the [movement baseline](../stride/movement/movement.json) after substituting the expected version and build IDs. Checks cover 3,840 spawn jumps, 1,920 ramp crossings, 150 cover positions, 3,072 opening races, 2,368 bot visits and 98 saved walk states. At ground level the measured speeds in m/s were 5.40 walking, 7.224 sprinting, 2.85 crouched and 8.52432 sprinting with a knife.

[All 384 pursuits](../roundtrip/chase/chase.json) reached their target. The 30 additional simulated bot games reproduced four brief contacts on three maps. All made progress within nine ticks at 20 Hz. Contacts remain in the record for future comparisons.

## Reproduce

Run the following offline command from the repository root with Python 3.10 or newer. The second command also checks the original ZIP and a running local server. Use the verification record supplied alongside that ZIP.

```text
python -I -B game/qa/relaybench_release.py
python -I -B game/qa/relaybench_release.py --archive PATH/ARDA-local-web-004126bc74cd.zip --url http://127.0.0.1:5081
```

For fresh comparisons use trusted private builds, isolated output folders, .NET 10 SDK, Node, Chrome, Python Playwright, psutil and websockets 15.0.1. ARCHIVE points to the Safestop extraction. LIVE is the original Safestop R4 development publication. FOLDSIGNAL is the earlier movement reference. Keep the original server binaries when comparing build digests. See [the long trial instructions](matches/README.md#reproduce) and [queue probe](queue/README.md#reproduce) for their separate runners.

```text
python -B game/qa/relaybench_browser.py CONTINUITY/verification.json SAFESTOP/verification.json scratch/browser
python -B game/qa/stride_movement.py FOLDSIGNAL ARCHIVE scratch/moves --candidate-release game/verification/arda-worlds/safestop/release.json
python -B game/qa/roundtrip_chase.py LIVE ARCHIVE scratch/pursuits
python -I -B game/qa/relaybench_release.py --recheck scratch
```

The replay checks the recorded native results field by field and compares their digests. Fresh timing and frame counts can differ. Keep results from different runs separate.
