# Tick ordering and coincident timestamps

Run from the repository root in PowerShell with .NET 10 and an extracted package. Choose a fresh output file each time. Use separate build directories for different releases.

```powershell
$player = (Resolve-Path .local-check/cornerrun/final/player).Path
$build = Join-Path $PWD .local-check/tickorder/outbox
dotnet build game/qa/TickOrderChecks -c Release "-p:GameDir=$player" --artifacts-path $build
if ($LASTEXITCODE) { throw "Build failed" }
dotnet "$build/bin/TickOrderChecks/release/BotNavigationChecks.dll" $player "$build/replay.json"
```

The harness checks the loaded DLL against the package and creates two-seat casual Yerevan rooms with a stopped clock. Each script places two to four periodic broadcasts at 100 ms. After the first periodic broadcast the player either keeps or changes yaw at each tick. Ordered commands can appear before, between and after these broadcasts, with one of nine command sequences (empty, E, e, F, EF, eF, FR, EFR or eFR). The final two ticks advance the clock to 150 and 200 ms.

| Token | Operation |
| --- | --- |
| P | Periodic state at current yaw |
| T | Apply a 0.05 radian turn, then tick |
| E | Other player equips the knife |
| e | Other player selects the current rifle again |
| F | First player fires the rifle |
| R | First player reloads |
| L | Advance 50 ms and tick |

For every script, the two immediate readers must receive byte-identical broadcasts. The harness replays those actual bytes into fresh server outboxes. Only a periodic state directly followed by another periodic state can be replaced. Reading through the first one retains it, while leaving it unread at the next write replaces it. Enumerating those choices covers every possible delivered subsequence for these scripts. The checks use packet identity to distinguish two byte-identical writes and require exact order, including each ordered command, the tick sealed by that command and the final tick. A separate capacity probe checks replacement at capacity and the retained prefix on overflow.

Every ordered pair of resulting streams runs through the original one-frame alignment decision from `cornerrun_wss.py` and a second pass using distinct candidate states. `unresolved` counts all pairs that still fail the second pass, including failures further along the streams. Group keys classify the number of same-clock ticks, presence of ordered events and presence of consecutive byte-identical ticks. Each example gives the original broadcasts, two wire streams and the zero-based source indices. A wire token is `[inputTimeMs, signature]`. Signatures identify the serialized round and player state within one script. Source indices and operation types are unavailable to the socket reader.

An absent match means neither of the actor's two candidates is common in that millisecond. An ambiguous match means both candidates qualify, including duplicate copies of one signature. The disjoint example converges at a later timestamp. The deeper and repeated examples have a shared signature in the third actor frame. The ordered example preserves equip, fire and reload on both streams even as the legacy comparison fails.

These are controlled scheduling cases. They establish possible deliveries under the server queue rules. Their relative frequency does not predict how often the 50 ms room timer and actual network sends produce these conditions.

## Session sweep

On Windows, append `--profile` to the same command and use a fresh output path. The separate profile calls the packaged `RoomDirectory.CheckSessions` directly. It creates a temporary SQLite file for synthetic accounts and removes it when done. It does not start the background timer or contact the live server.

Each pass fills 11 consecutive rooms with the same 16 verified session identities. The first pass explicitly leaves each previous room. The second keeps seats for reconnect. At room indices 0, 5 and 10, the fixture verifies the population, warms up once and records 11 consecutive checks in microseconds. All holds must still be inside the original reconnect window. The fixture logs out one profile, expires a second session in storage and removes a third. Every affected binding must close and the other 13 must remain per room. Wall-clock costs vary by machine. Compare them under equivalent load.
