# Rimshift paired checks

Run from the repository root on Windows with .NET 10, Python 3.11+, Playwright with Chrome and Node. Use two local published servers and keep a quiet CPU window for the final timing passes.

```powershell
$env:PYTHONPATH = (Resolve-Path ../browser-tools).Path
./game/qa/rimshift_checks.ps1 -Before .local-check/wheeltrack-run -Old http://127.0.0.1:5081 -After .local-check/rimshift-run -New http://127.0.0.1:7072
```

The [runner](../../../../qa/rimshift_checks.ps1) uses the [Wheeltrack checks](../../wheeltrack/checks/README.md) on both publications and rechecks six signatures against the original Wheeltrack receipt. It then adds pursuit controls. The result is `.local-check/rimshift-checks/verified/regression.json`. All 3,022 client files matched byte for byte. The client check compared the published files directly.

## Moving goals

Each of the 384 starting seats pursues the player in the matching seat on the other team. That runner takes the ordinary route to the deck. The follower requests a new plan only when the game permits it. Each 60 Hz tick records both actors’ coordinates, yaw, wall-contact sequence, route cursor and any new plans. The trace includes a torso sight check from follower to runner. The walkers share terrain, with no reserved cells or player collisions. Arrival means both routes finished and the follower requires no new plan on that tick.

All 384 pursuits matched over 385,130 ticks. Followers made 8,296 route requests, received no empty routes and registered seven wall contacts in each build. Maximum final separation was 1.201 m rounded up. These ordinary departures exercise goal changes. The separate edge tests exercise the recovery when the first route is empty.

## Retained controls

The two teams repeated 2,368 fixed visits and 3,072 races on all 24 maps. Every trajectory, including 59 contacts in 46 visits, matched. Of 660,274 directed sight probes, 167,564 were clear. The checks also covered 150 cover points, 286 directed paths, 22 guided walks and both servers’ silent defaults, saved audio choices and waiting-room mute. The 31 live rooms on each build passed their activity thresholds. Their clocks and scores vary with scheduling.

## Local timing

Four fresh processes replayed the 2,368 fixed visits in Wheeltrack, Rimshift, Rimshift, Wheeltrack order. Each replay must match all trajectory digests. Timing includes simulation, traces and hashing after the navigation mesh is ready. An initial comparison overlapped browser captures and averaged 4.430 s and 5.461 s CPU. We repeated the comparison in a quiet window, pinned to logical processor 4 with .NET tiering disabled. The [receipt](regression.json) retains that repeat.

| Mean seconds | Wheeltrack | Rimshift |
|---|---:|---:|
| Process CPU | 3.438 | 3.531 |
| Wall clock | 3.598 | 3.575 |

Rimshift averaged 2.7% more CPU in the repeat. The elapsed ranges overlapped. Two runs per build are too few to infer a change in live match latency.

To replace the default timing with the pinned repeat, run the following after the first command in a fresh PowerShell process. Close it afterwards so that the affinity and .NET settings apply only during the test. Choose another available logical processor if needed.

```powershell
$ErrorActionPreference = 'Stop'
$env:PYTHONPATH = (Resolve-Path ../browser-tools).Path
$env:DOTNET_PROCESSOR_COUNT = '1'
$env:DOTNET_TieredCompilation = '0'
$process = [System.Diagnostics.Process]::GetCurrentProcess()
$mask = 1 -shl 4
$process.ProcessorAffinity = [IntPtr]$mask
$Scratch = '.local-check/rimshift-checks'
$Before = '.local-check/wheeltrack-run'
$After = '.local-check/rimshift-run'
$run = 0
foreach ($stage in 'before','after','after','before') {
    $package = if ($stage -eq 'before') { $Before } else { $After }
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$Scratch/cost-$run.json"
    if ($LASTEXITCODE) { throw "Replay failed." }
    $run++
}
python -B -X utf8 game/qa/wheeltrack_checks.py $Scratch $Before $After
if ($LASTEXITCODE) { throw "Trajectory comparison failed." }
python -B -X utf8 game/qa/rimshift_checks.py $Scratch
```
