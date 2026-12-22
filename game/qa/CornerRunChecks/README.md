# Corner contacts and movement timing

Run in a fresh PowerShell session at the repository root with .NET 10. Give each extracted release its own build directory and new output file. The check links the shipped server DLL and verifies the loaded assembly against its SHA-256 before measuring.

```powershell
$player = (Resolve-Path .local-check/runningfire/tuned/player).Path
$build = Join-Path $PWD .local-check/cornerrun/bench/replay
$env:DOTNET_TieredCompilation = '0'
dotnet build game/qa/CornerRunChecks -c Release "-p:GameDir=$player" --artifacts-path $build
if ($LASTEXITCODE) { throw "Build failed" }
dotnet "$build/bin/CornerRunChecks/release/BotNavigationChecks.dll" $player "$build/report.json"
```

## Contact trials

Each trial repeats three times from the team's original spawn heading, using zero-based seats. Slot 35 is the knife and 19 is the M4A4. The player sprints forward for one second, or switches shortly before the first corner to braking, crouching while moving or releasing Shift while continuing to walk. The switch occurs at the same simulation time for each clock. The last approach tick ends at the input event, then the clock restarts. For uninterrupted sprints the change sample is the endpoint.

Each row records positions in millimetres and the change in the server's wall contact sequence. A null firstMs means no detected contact. Otherwise it gives the end of the first reporting tick rounded to milliseconds. Compare contact counts with the same action at 60 and 240 Hz. A missed corner can happen while every recorded endpoint is legal. The check rejects invalid endpoints, failure to stop after braking and inconsistent repeated results. It preserves misses for comparisons across releases.

For each brake, crouch or walk case the runner also replays 111 switch times once each. The first element of `windowCounts` corresponds to 100 ms before the fixed switch time. Each subsequent element advances one millisecond through 10 ms after the fixed time. A zero can be correct when an early brake stops short. Compare the same element across all five schedules.

## Timing trials

The timing loop uses 10 or 16 players split evenly across both teams, with equal numbers of rifles and knives. Each starts from an authored seat, 0 through 4 or 0 through 7 on each team. Every case runs 16 one-second warmups and 100 measured replays. In allSprint everyone sprints. In varied, repeating groups of four sprint, sprint, walk and crouch. A final pair starts sprinting in ten-player rooms. After one third of the tick count, the first sprinter in each pair releases movement and the second crouches while holding forward.

Each timing sample measures elapsed microseconds for one loop calling Player.Move on all players. Nearest-rank percentiles are host-specific. The varied median can hide the opening sprint cost. The measurements exclude respawns, input updates, AI decisions, networking and rendering. They do not estimate room capacity.
