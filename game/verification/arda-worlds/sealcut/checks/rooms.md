# Coil Market · Classic room replay

**The same clock gave the same bot activity on all four combinations of assembly and artwork.** With two teams of two, one stationary Cyan host leaves one Cyan bot and two Amber bots. This setup measures activity and sensitivity to timing. It cannot establish game balance.

## Live samples

[The live sampler](regression.json) requested a delay of 35 ms between polls. A round could end during the 90-second observation window. The sampler counted unique opposing hits in playing states, excluding any hit first seen in the final state.

| Publication | Sample | Playing snapshots | Bot users | Hits on bots | Hits on host | First bot hit on bot, s |
|---|---:|---:|---:|---:|---:|---:|
| Reedwax | 1 | 1229 | 3 | 11 | 0 | 4.175 |
| Reedwax | 2 | 1899 | 3 | 15 | 0 | 4.175 |
| Sealcut | 1 | 1693 | 2 | 13 | 0 | 4.302 |
| Sealcut | 2 | 1651 | 3 | 16 | 0 | 4.302 |

The SHA-256 digests of the original native logs were `e7333fbe8629803ac76801fb3a5a82144338e1b0a0c55f535b7780ed33dc5f48` and `bd8a898764186cf8758f2cda19ab1e730cf5c5b490f0e4176a6fbc6155ba4241`, in release order.

## Matched replay

[All four combinations](rooms.json) replayed the same 47 schedules, for 188 rooms. Their hashes agree through every end-of-tick path, impact time, pair of seats and winner. Bot hits ranged from 9 to 16, with no hits on the host. Each assembly ran in a separate process for each web tree.

The first 46 schedules come from the Reedwax clock test. All three bots fired on every schedule. To investigate the two-user sample, we separately tried 128 uneven schedules using only the earlier build. One gave two users. We added this case to the paired run as a diagnostic.

Repeating **48, 49, 44, 43, 49, 43, 52, 43, 47 ms** produced two active bots, 15 hits on bots and a Cyan win at 52.065 seconds in all four combinations. This reproduces the two-user count. The original 13-hit tally with two users did not recur. The live logs lack an exact series of tick times.

## Repeat

Use Python 3.10+ and the .NET 10 SDK from the repository root.

```powershell
python -B game/qa/sealcut_rooms.py .local-check/reedwax-live .local-check/sealcut-live .local-check/room-repeat
```

The [driver](../../../../qa/sealcut_rooms.py) checks the assembly hashes, scripts and revisions. Compare its `rooms.json` with the archived JSON on the same runtime. The scratch directory keeps per-room motion hashes and individual hit records.
