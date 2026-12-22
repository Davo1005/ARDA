# Seat authority replay

Run with .NET 10 on Windows from the repository root. Use the extracted release as the player directory and choose a new output file. The build links its server DLL, then the harness compares the loaded assembly's SHA-256 with that release.

```powershell
$player = (Resolve-Path .local-check/cornerrun/final/player).Path
$build = Join-Path $PWD .local-check/seatclock/authority/replay
dotnet build game/qa/TickOrderChecks -c Release "-p:GameDir=$player" --artifacts-path $build
if ($LASTEXITCODE) { throw "Build failed" }
dotnet "$build/bin/TickOrderChecks/release/BotNavigationChecks.dll" $player "$build/report.json" --authority
```

For the second release change the player path to `.local-check/seatclock/player` and use a different build directory. The reports should match after excluding the `server` digest.

## What the replay checks

The test opens three fresh SQLite identity stores using a process-local `ECONOMY_DB_PATH`. It restores the previous setting and removes the temporary directory on exit. No personal database, web server or live login is needed. It calls the real directory's private `CheckSessions` method through a .NET unsafe accessor. Each call represents one periodic check. No background timer runs.

A separate three-seat probe gives two sessions the same store and identifiers. The first read encounters an unreadable fixture. An intervening custom predicate restores the fixture before the second read. The first binding must be revoked and the second retained in that same sweep.

The main replay tracks 23 bindings in separate rooms, checking each room's active and held counts alongside the binding's revocation task. It uses repeated profile and session identifiers across stores, distinct sessions for one profile and one session identifier shared by different profiles.

- Removing a stored session before an equip command must immediately block the command. The next sweep must remove the held copy.
- Explicit logout must remove exactly the matching active and held bindings. A second logout removes none.
- Storage removal, expiry and direct revocation affect only their intended bindings. Other active sessions can still equip, while held seats cannot issue commands.
- A damaged third store and custom predicates returning false or throwing I/O and JSON exceptions must leave healthy sessions intact. The next sweep must detect new expiry in a different store.

The report records the server digest, aggregate fixture counts, nine checkpoint populations, command results and the separate recovery result. It contains no identifiers, session strings, account data or database paths. The replay checks changes committed between sweeps. It does not measure the timer's scheduling latency or concurrent request timing.
