# Coil Market · Classic room clocks

**The server and artwork combinations matched on every clock.** We ran 47 schedules in each of four combinations, for 188 rooms. The complete replay hash also matched the [Quilltip clock study](../../quilltip/checks/rooms.md).

## Live samples

The [paired room test](regression.json) requested a 35 ms wait between polls. A round could finish before the 90-second observation window closed. The counter includes unique opposing hits published in playing states and excludes any winning hit seen only in the final state.

| Publication | Sample | Playing snapshots | Bots using devices | Hits on bots | Hits on host | First bot hit on bot, s |
|---|---:|---:|---:|---:|---:|---:|
| Quilltip | 1 | 1312 | 3 | 12 | 0 | 4.413 |
| Quilltip | 2 | 1353 | 3 | 14 | 0 | 4.413 |
| Nightpost | 1 | 1709 | 3 | 12 | 0 | 4.184 |
| Nightpost | 2 | 1358 | 3 | 13 | 0 | 4.456 |

The original room logs in scratch have SHA-256 digests `5e9df562b1451f045b90db949ed13eefc9cf008d70300ab26e29086836a6fae1` and `a7bf3c27a84375fac273eb3d528226132ac3f71ee54e2b5c04092f001fd9d027`, in release order.

## Matched schedules

[The replay](rooms.json) used each server DLL against both web directories in isolated native processes. One Cyan host stayed still. The other three seats were bots. The test advanced the published room clock in fixed steps or repeating sequences and compared the players' per-tick paths, impact times, participants and winners. The live logs do not contain a complete tick history.

The first 46 schedules yielded three active bots each. The deliberately uneven diagnostic schedule from the earlier release produced two active bots, 15 bot hits and a Cyan win at 52.065 seconds on every combination. Hits on bots ranged from 9 to 16 per schedule. None struck the host. One Cyan bot faces two Amber bots when the host stays still, which limits what the outcome says about team balance.

## Repeat

After running the paired suite, use Python 3.10+ and the .NET 10 SDK from the repository root.

```powershell
python -B game/qa/nightpost_rooms.py .local-check/quilltip-live .local-check/nightpost-live .local-check/room-repeat
```

The [driver](../../../../qa/nightpost_rooms.py) checks the assembly hashes, script hashes and sector revisions before comparing results with Quilltip. The scratch folder holds the summary `rooms.json` and each replay's motion digests and impact records.
