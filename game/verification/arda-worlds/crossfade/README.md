# ARDA · Crossfade · December 22, 2026

[Compare the captures](index.html) from both teams. Choose rotation, the first second of a round, rejoining, or rejoining and rotating together. Select any frame to see the full image. This page works offline.

## Player change

During a match the renderer changes the hand image size as the canvas crosses a resolution threshold. The [previous build](../coldframe/README.md) kept preparing the old size until the next phase. It also processed a newly requested weapon in its original catalogue position, even when the player was already waiting for it.

[The new client](https://github.com/Davo1005/ARDA/commit/dbd8768a3e7d4a1a680c10c1d3c8505e48d2c002) checks the actual backing size after rendering. It cancels obsolete preparation when the size changes between 512 and 720. A six-pixel reflow within the same size did not restart the worker. Sending an equip command promotes an already queued image to the next position. The in-flight request stays paired with its response. Only the server can change the active weapon. Early foreground draws still take precedence over late replies.

## What changed on screen

| Scenario | [Cold Frame](../coldframe/player.json) | [Crossfade](player.json) |
|---|---:|---:|
| Obsolete worker requests after the first rotated frame across two seats | [30](turn-start/summary.json) | [0](turn-end/summary.json) |
| MAC-10 switches using prepared images after rotation | 0 of 2 | 2 of 2 |
| First-second choices using prepared images in the controlled test | [0 of 2](direct-start/summary.json) | [2 of 2](direct-end/summary.json) |
| Other queued jobs ahead of MAC-10 and P90 after rotating on rejoin | [15 and 14](return-start/summary.json) | [0 and 0](return-end/summary.json) |
| Cache hits after four scale transitions in the isolated test | [5 of 72](memory-start/summary.json) | [72 of 72](memory-end/summary.json) |
| Maximum retained RGBA size across eight cache scenarios | 71.13 MiB | 72.66 MiB |

**Rotation.** Two Chrome clients in the same Casual room changed orientation in opposite directions while their workers were active. No delay was injected. Each selected the MAC-10 after the queue drained. The arena draw containing that switch measured 50.7 and 32.7 ms before and 0.6 ms on each seat after. Both users saw the correct ammo and shot cue. All eight source RGBA hashes matched across builds. These two samples do not predict frame rate. The initial rotation itself still took up to 102.4 ms on this run, compared with 47.3 ms previously.

**First second.** The [direct test](../../../qa/crossfade_direct.py) controls how much work can finish before the switch. It holds a genuine knife response until an equip command, permits one further response, then holds the third until the shot. Playing snapshots were delayed by at least 220 ms. The two new selections occurred 448 and 322 ms after the first playing snapshot. MAC-10 and P90 were the next jobs. Their first hand buffers came from the worker. Both matched the synchronous reference. Each real peer confirmed one shot and the same ammo. The test changes delivery times in the browser and leaves server rules intact.

**Saved finishes.** Four returns per build used two clients, one with custom audio and one with defaults. The test withheld a real image until after the first foreground draw, then delivered it. Ten source hashes matched across builds. The M4A4, MAC-10 and P90 retained their selected finishes. No late reply replaced a visible hand. The first new selection was drawn 775–959 ms after the restored state on this build. The largest gap observed between frames was 163 ms. Delays, rendering cost and automated input all contribute to those times.

**Memory.** The isolated test exercised two sizes, both teams, finish edits, multiple queued choices, an unchanged-size repeat and canceled responses. All 144 measured surfaces per build matched independent renders. Preparation took 103 jobs instead of 40 because the worker now prepares the resized loadout. The cache held at most 21 surfaces and recorded 87 evictions compared with 91 previously. The memory calculation includes the pixel data for cached hand canvases. Browser heap, GPU copies, reload layers and temporary allocations are outside the measurement. The small-screen tests ran in desktop Chrome. An actual low-memory phone remains untested.

## Release checks

* [All 24 maps](worlds.json) retained the same revisions and outcomes on both teams. The runs covered 384 pursuits, 3,072 races, 2,368 bot visits, 2,211,840 moving visibility samples and 364 WebGL and software cover views. The six earlier pursuit contacts remained. There were no exposed spawn seats or fixed-route wall contacts.
* [First frames](first-end/summary.json), [3,468 poses](edges-end/summary.json), [Gun Game](ladder-end/summary.json), [scoped respawns](respawn/summary.json), [210 finishes](skins.json) and [delayed shots](delayed/summary.json) passed. Background sound and steps stay off by default. The audio choices saved by the player were preserved.
* [Private rooms](rooms.json), [seat returns](handoff.json), [local HTTPS](https.json), [WSS](wss.json), [rollback](recovery.json) and [two builds of both archives](reproduced.json) passed. The [player](player.json) and [internal server](internal-server.json) ZIPs remain under `../ARDA-Verified-dbd8768/` on the build machine. Public deployment awaits the founder's project, address, access, persistent storage, production mail, distribution clearance and external checks.

From the repository root run the offline verifier. Add the port only when the matching package is running locally.

```text
python -I -B game/qa/crossfade_check.py
python -I -B game/qa/crossfade_check.py --port 5081
```

To repeat the browser measurements use Chrome, Playwright and fresh output folders. Run once per extracted package and matching receipt. Keep existing profiles separate from the temporary test installations.

```text
python -B game/qa/crossfade_turn.py PLAYER RECEIPT TURN
python -B game/qa/crossfade_direct.py PLAYER RECEIPT DIRECT
python -B game/qa/crossfade_rejoin.py PLAYER RECEIPT REJOIN
python -B game/qa/crossfade_memory.py PLAYER MEMORY --receipt RECEIPT
```
