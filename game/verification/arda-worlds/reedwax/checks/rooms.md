# Coalclay · Gun Game replay

**Changing only the clock reproduced both pairs of live impact counts.** At 38 ms the bots hit one another 16 times and the host once. Alternating 38 and 39 ms yielded three hits on bots and eight on the host. Both results held on all four combinations of server and artwork. All three bots fired in both examples.

## What the live counter saw

[The four live rooms](regression.json) used one stationary host and three bots in Gun Game. The original sampler requested a 35 ms delay between polls. It counted unique opposing impacts from the host's **playing** snapshots. It omitted any event first published in the final snapshot. A player who scores with the third device ends the round, so the 90-second observation window can contain fewer than 90 seconds of play.

| Publication | Sample | Playing snapshots | Bot hits on bots | Bot hits on host | First bot hit on bot, s |
|---|---:|---:|---:|---:|---:|
| Loomshade | 1 | 653 | 16 | 1 | 8.729 |
| Loomshade | 2 | 653 | 16 | 1 | 8.729 |
| Reedwax | 1 | 501 | 3 | 8 | 9.113 |
| Reedwax | 2 | 493 | 3 | 8 | 9.113 |

All three bots used their devices in all four rooms. The host hits and first impact times come from the original native room logs. Their SHA-256 digests were `802d44e9db8c67139bd21792bb4aae420077d81160998137898934b6465adaca` and `378521e772d0e42a3b36574f039df89edc46514a886cba6b285c9faccd451a1d`, in release order.

## Controlled replay

[The matched schedules](rooms.json) vary the room clock and hold the starts and inputs fixed. Both server assemblies ran against each of the two web directories, including the two crossed combinations. Each combination ran in a separate native process. Every tick used the published room's own movement and fire logic. The stopped test clock advanced by whole milliseconds.

All four combinations produced the same replay hash across 46 schedules each, 184 rooms in total. The hash includes the player trajectories, impact times and participants, and the winning seat. Five schedules reproduced the 16 and 1 split, and three reproduced the 3 and 8 split. These are two of the matched examples.

| Repeating interval, ms | First bot hit on bot, s | Hits on bots | Hits on host | Round end, s | Winner |
|---|---:|---:|---:|---:|---|
| 38 | 8.854 | 16 | 1 | 25.498 | Cyan 2 |
| 38, 39 | 9.124 | 3 | 8 | 21.791 | Amber 1 |

Across all 46 schedules, hits on bots ranged from 2 to 19. All three bots used a device in 38 schedules. Two bots did so in the other eight, on every build pairing.

The room checks read the web directory to load the map, navigation and revision. They do not execute a browser or measure rendering cost. The live sampler did not log every elapsed interval. The repeat shows whether timing can produce these outcomes and whether either server or content tree changes a fixed replay.

## Repeat

From the repository root use the .NET 10 SDK and Python 3.10+.

```powershell
python -B game/qa/reedwax_rooms.py .local-check/loomshade-live .local-check/reedwax-live .local-check/room-repeat
```

Compare `rooms.json` in the new scratch directory with the archived JSON on the same runtime. The [driver](../../../../qa/reedwax_rooms.py) checks the two server DLL hashes and both script and revision pairs, then tests the four complete replays for equality. The detailed per-tick path hashes and per-impact seat records remain in scratch.
