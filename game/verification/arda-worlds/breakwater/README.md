# Breakwater · Spindle Quay

[Compare the two approaches](index.html) · [Open the local game](http://127.0.0.1:5081/?world=cape-town)

The route to the eastern sailmakers’ loft passes a stair rail and then an outer wall. With irregular movement intervals four bots could brush both surfaces in the same visit. The new steering clears those two turns in all 64 previously affected visits. The 2,048 primary trials retain their cell plans and arrival times.

## What changed

A bot can take a long step and finish past a corner while still inside the 75 mm arrival tolerance. At the next update its old velocity carries it toward the wall. Full input along the new path leaves less acceleration available to cancel that drift.

[BotRoute.cs](../../../work/full-game/PrismYard.Server/BotRoute.cs) now checks clearance from the bot’s feet on passing a perpendicular turn into a run of at least two cells. If the next 150 mm in the incoming direction are blocked, the bot requests at most half speed along the exit until it has advanced 75 mm. Tight turns detected before arrival retain the earlier quarter-speed exit limit. The branch uses the grid and current position. It has no map or wall identifiers. The planner, player physics, human controls, weapon handling, cover and client files are unchanged.

## Results

| Replay | Bluewake | Breakwater |
|---|---:|---:|
| Primary irregular visits with a wall contact | 64 / 2,048 | 0 / 2,048 |
| Contacts in those visits | 128 | 0 |
| Fixed-rate visits with a contact | 0 / 160 | 0 / 160 |
| Additional timing trials with a contact | 2,964 / 3,456 | 532 / 3,456 |
| Contacts in those additional trials | 5,834 | 906 |

- [Matched photographs](views/README.md) show C4 and A2 in WebGL and Canvas at the old contact steps. At those times the gap to the divider is about 19 mm and the gap to the outer wall is about 31 mm. The interactive paths use recorded positions. The photographs stay at the original impact step.
- [Timing variations](traces/README.md) replace 71 or 100 ms intervals, either singly or throughout the visit. No trial touched a wall it had previously avoided. All 3,456 arrivals followed the old plans. In 32 runs arrival took 45 or 314 ms longer. Another 80 arrived sooner. The remaining 3,344 retained their times. These are deterministic movement replays with empty routes. They do not cover every possible network delay or crowd.
- [CPU measurements](traces/README.md#timing) found about 12 µs more steering work per complete eastern visit and 7 µs more per western visit. Steering allocated no managed memory in the measurement loop. These are local CPU results.
- [Checks on all 24 maps](checks/README.md) matched 2,368 fixed-goal visits, 384 pursuits, 3,072 opening races and 2,211,840 moving sight decisions. The wider tests still have 27 fixed-goal contacts and six pursuit contacts. The 22 guided walks, 98 progress states, live rooms and saved sound settings passed. Ambience and footsteps remain off by default.

## Local release

The [previous publication](../bluewake/README.md) and this one have identical client packages. The [atlas](atlas.json) retains all 144 photos and their cameras. A [clean launch](portable.json) from 1,318 indexed game and startup files loaded all 24 maps. Both [local listeners](release.json) served 1,144 verified assets each. The [Harbour walk](live.json) passed on touch at 5081 and keyboard at 5080, including resume, reopening and replay.

A server restart is essential after updating. The map revisions are the same in both builds. On this Windows build the server assembly changed from `f7249a8c98bb` to `7f4cccae1902`.

## Repeat

Use Python 3 and the .NET 10 SDK from the repository root. The first command publishes to a temporary directory and exercises the four movement schedules on both lofts, the five fixed rates and two street turns. It leaves the running game alone. To check an existing publication, pass its directory as the argument.

```powershell
python -B game/qa/breakwater_smoke.py
python -B game/qa/breakwater_trace.py verify game/verification/arda-worlds/breakwater/traces
```

For matched captures use Bluewake at `368a0e10b573` and the current release as separate publications. See the [trace driver](traces/README.md#repeat), [photo setup](views/README.md) and [paired game checks](checks/README.md).

## Open work

Start with Frostwheel’s 26 fixed-goal contacts. Two separate follow-ups concern the [streaks visible from the loft threshold](views/after/webgl-a2-rail.webp) and the residual contact at wall 22 when C4’s step 625 is shortened to 16 or 36 ms.
