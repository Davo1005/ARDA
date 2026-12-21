# ARDA · Cold Frame · December 22, 2026

[Compare the first-person views](index.html) for either team. The gallery uses real compact gameplay captures, timings from a separate foreground probe, Gun Game first frames and a scoped respawn. It runs offline from the repository with the previous [Lens Return](../lensreturn/README.md) evidence present.

## First switch

The previous background queue covered eight guns and the primary knife. The R8 Revolver, XM1014, AUG, Desert Eagle, MP7, FAMAS, P250, P90 and MAC-10 still required synchronous rendering on first use. [The new client](https://github.com/Davo1005/ARDA/commit/57f172e74750b86bd45fc4562ce5d25f9d67fda3) prepares those nine after the original choices. The queue uses the equipped finish, team and scale. It refreshes matching cache entries so new work cannot evict an already prepared starter from a partially populated cache. Each phase can stop outstanding work. If the player switches early or workers are unavailable, normal rendering still produces the first frame.

[Before](baseline/preload.json) and [after](preload.json) each include both teams, two surface sizes and base and painted finishes. The table covers the nine new slots. Each row has 36 observations per build.

| Surface | Median before | Median after | Over 16.67 ms before → after | Median queue completion before → after |
|---|---:|---:|---:|---:|
| 512 | 20.90 ms | 0.10 ms | 22 → 0 | 415 → 817 ms |
| 720 | 35.25 ms | 0.10 ms | 34 → 0 | 514 → 1,075 ms |

Across the 72 observations the median fell from 26.2 to 0.1 ms. The timer covers observing the player, preparing the foreground and submitting the draw **after background preparation completes**. Network, presentation and pixel readback are outside the timer. The previous and current runs had different concurrent workloads. Browser timings vary. These results do not predict an FPS increase.

The larger queue takes more background work. The 18 prepared RGBA surfaces occupy up to 30.03 MiB at 512 or 59.35 MiB at 720, excluding browser overhead. The cache cap remains 21. Deliberately skipping preparation still took a median of 28.05 ms to draw a first uncached gun on this candidate. Test direct joins and rapid changes during that first second next.

## What players saw

* In [the previous room](swap-start/summary.json), all 18 first switches to those nine guns used the synchronous path. In [the new room](swap-end/summary.json), all 18 used the actual worker buffers. Both users saw matching ammo and events, and all hand image hashes matched between builds. The new preparation timings were at or below 0.1 ms, near the browser timer resolution.
* [Worker tests](cache.json) cover no preload, a late response after a team change, a racing first draw, a blocked worker, a missing module and reusing the oldest starter in a nearly full cache. The [finish test](skins.json) covers 210 finishes. The [first-frame probe](first-end/summary.json) covers 544 draws per build, including forced switches, finish changes and respawns. It deliberately bypasses preparation. The [pose probe](edges-end/summary.json) covers 3,468 positions per build. No isolated silhouettes or interior cuts were found. The closest muzzle margin was 26.08 px and the minimum distance to the reticle was 17 px.
* In four [Gun Game matches](ladder-end/summary.json) per build, both clients saw the M4A4, Five-SeveN and AK-47 sequence, including two matches with delayed snapshots. Worker requests across the eight seats fell from [103](ladder-start/summary.json) to 55. Requests outside the three allowed slots fell from 52 to zero. Each build covered eight promotions, eight respawns, 12 turns, 40 shots and four reloads.
* In [two separate Casual matches](respawn/summary.json) the player held zoom and fire across a tag. The first return frame showed a full M4A4 at 1× without another shot. Selecting the AWP again required a fresh right press for 3×. A new shot fired once. One direction used delayed delivery.
* Both teams passed [24 unchanged maps](worlds.json), including 384 pursuits, 3,072 races and 2,211,840 visibility samples. Six previous pursuit contacts remained, with no exposed spawn seats or fixed-route wall contacts. Starting from rest, first-second distances were 5.40 m walking, 7.224 m sprinting, 2.85 m crouching and 8.524 m sprinting with a knife. Both WebGL and software cover checks matched the previous build. Background audio and steps remain off by default. Saved preferences survived rollback.

## Packages and scope

[Player ZIP receipt](player.json) · [Internal server receipt](internal-server.json) · [Repeat builds](reproduced.json) · [Rollback](recovery.json) · [Local WSS](wss.json) · [Room inventory](rooms.json) · [Seat recovery](handoff.json)

The two variants each reproduced byte for byte. One repeat of the internal server test timed out waiting for a peer reload during concurrent tests. A fresh rebuild passed with the original timeout and matched the first archive. The player ZIP and internal server ZIP stay on the build machine under `../ARDA-Verified-57f172e/`. Hosting, address, access, production mail, distribution rights and external device/network checks remain open. There was no public deployment.

Run from the repository root with Python assertions enabled. Omit the second command away from the matching local game.

```text
python -I -B game/qa/coldframe_check.py
python -I -B game/qa/coldframe_check.py --port 5081
```

For new Chrome captures provide Playwright, an extracted verified player, its receipt and unused output paths. Use the same first, edges and ladder commands on the previous package. Use `--expanded` instead of `--all-firearms` on the previous package, and add `--reference` for its remaining-slot room.

```text
python -B game/qa/coldframe_first.py PLAYER RECEIPT FIRST
python -B game/qa/coldframe_edges.py PLAYER EDGES --receipt RECEIPT
python -B game/qa/coldframe_ladder.py PLAYER RECEIPT LADDER
python -B game/qa/coldframe_respawn.py PLAYER RECEIPT RESPAWN
python -B game/qa/quickdraw_matrix.py PLAYER MATRIX
python -B game/qa/quickdraw_matrix.py PLAYER PRELOAD --prepared --compare MATRIX --all-firearms
python -B game/qa/quickdraw_cache.py PLAYER CACHE.json --all-firearms
python -B game/qa/escapement_swap.py PLAYER ROOM --receipt RECEIPT --remaining
```
