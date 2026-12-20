# Icebound · Frostwheel

[Compare both teams in the local viewer](index.html) · [Open Frostwheel](http://127.0.0.1:5081/?world=montreal)

The raised workshop path has two approaches. Cyan passes the toe of a ramp. Amber runs alongside the tall landing. A bot could follow the correct route and still spend nearly two seconds pushing toward the side of the landing. The new steering settles the turn and carries the bot parallel to the edge.

## Where the movement went

The contact counter rose once on each of 26 routes at 60 Hz. Replaying both axes showed that the wall sweep let each step through. A subsequent check against the raised floor rejected a small part of the movement. One recorded contact could cover 115 consecutive corrections.

| Trip | Runs | Restricted steps before | After |
|---|---:|---:|---:|
| Cyan to Transom Studio | 8 | 8 | 0 |
| Cyan to the opposite spawn | 1 | 1 | 0 |
| Amber to the green parlour | 8 | 920 | 0 |
| Amber to the green kitchen | 8 | 920 | 0 |
| Amber to the opposite spawn | 1 | 110 | 0 |
| **Total** | **26** | **1,959** | **0** |

Open [the comparison](index.html) from the downloaded repository. The map moves through the recorded steps. The [20 photographs](views/README.md) stay pinned to the first old contact so the two editions can be compared at the same instant. The two Amber rooms share the same approach. Their camera angles differ.

## Steering and trade-offs

[BotNavigationMesh](../../../work/full-game/PrismYard.Server/BotNavigationMesh.cs) tests for a raised edge at the middle of a straight run and checks room for lateral correction at both ends. [BotRoute](../../../work/full-game/PrismYard.Server/BotRoute.cs) uses the existing quarter-speed turn limit over the first 75 mm. It holds the current transverse position until the final 75 mm, then aims back at the original waypoint. The planned cells stay the same. The change is confined to bots. The player integrator, floor geometry, collision rules, equipment, client and sound controls stay intact.

- [Native replay](traces/README.md) covers the three rooms and the opposing spawn from all 16 starts, facing the route or using a fixed heading. Five constant rates and four irregular schedules with eight phases give 4,736 trials per build. The candidate kept all cell plans and all feet grounded. None of the 2,697,232 steps were limited by walls or floors. The 2,812 control visits matched.
- At 60 Hz seven affected visits took one extra step, thirteen took two and six took three. Under irregular intervals the difference ranged from 210 ms sooner to 632 ms later. The largest delay came from C2 overshooting two turns while heading for the opposite spawn. That timing issue remains open.
- The [CPU comparison](traces/comparison.json) measured roughly 3–4 µs more steering per affected visit on this computer. The loop allocated no additional managed memory while steering. These timings exclude rendering and network transport.
- [Opponent checks](checks/README.md) preserved all 600 visibility windows across 416 directed pairings against stationary opponents. First exposure came up to two ticks later. Some individual ticks changed as the players moved. Sight and the aimed pulse agreed throughout. The separate moving opening test retained all 2,211,840 decisions.

## Release checks

Only these 26 of the 2,368 standard visits changed across the 24 maps. The single remaining contact in that test is at Ink Junction. All 384 pursuits, including their six prior contacts, and the 3,072 opening races matched. The previous 2,048 irregular loft trials and 160 fixed-rate loft runs still passed. The [gameplay record](checks/regression.json) includes both teams, cover, the 22 guided walks, live rooms and the Frostwheel story. New players start with ambience and footsteps off. Saved choices still apply.

[Breakwater](../breakwater/README.md) at `5bbc04256244` is the baseline. The server assembly on this machine changed from `7f4cccae1902` to `d3159d06cced`. All 3,094 client files, 24 world revisions and 144 [atlas photos](atlas.json) match. After pulling, restart the server to use the changed bot logic.

A [clean launch](portable.json) used 1,318 files from the Git index. The [two local ports](release.json) served 1,144 verified assets each. The [Bicycle walk](live.json) passed on touch at 5081 and keyboard at 5080, including resume, reopening, reloading completion and replay.

## Repeat

From the project root use Python 3.10+ and .NET 10 SDK. The first command builds an isolated server and checks all 4,736 visits without starting a browser. Pass an existing publication directory to skip the server build. The second verifies archived measurements without a running game.

```powershell
python -B game/qa/icebound_smoke.py
python -B game/qa/icebound_trace.py verify game/verification/arda-worlds/icebound/traces
```

For the full comparison follow the [motion and CPU notes](traces/README.md), [photo setup](views/README.md) and [24-map replay](checks/README.md). Use separate scratch account stores for the two local builds.
