# Wheeltrack paired regression

From the repository root on Windows, serve the Ferrule and Wheeltrack publications on separate loopback ports and install the Playwright browser used by the existing audio checks. Use .NET 10, Node and Python 3.11+.

```powershell
$env:PYTHONPATH = (Resolve-Path ../browser-tools).Path
./game/qa/wheeltrack_checks.ps1 -Before .local-check/ferrule-rack -Old http://127.0.0.1:7052 -After .local-check/wheeltrack-run -New http://127.0.0.1:7062
```

The script writes to `.local-check/wheeltrack-checks/verified/regression.json`. Each set of 2,368 independent visits uses its publication’s server assembly. The trace includes every planned cell, route cursor, coordinates, yaw and wall-contact counter at 60 Hz. The runner and the opposite seat’s fixed spawn exchange visibility probes at 10 Hz and arrival. Each trace is checked against the stock checks for arrival tick, error and plan count.

Both engines produced identical visit traces over 1,963,072 ticks, with 167,564 positive results among 660,274 directed sight probes. The standard routes retain 59 contacts on 46 visits. The first-run steering change is exercised separately at nonstandard starting points. The 3,072 race comparisons retain both assignments, seat data, first contact, deck entry and complete leg results.

Room timing, movement totals and scores vary with scheduling. Both 31-room runs require all bots to move, and check zone entry, relay carriers and solo scores as applicable. All client paths and bytes matched. The camera check still ran all 22 walks with 76 stops, plus 286 directed paths. Browser audio checks run on each served package and include the waiting room.

The four subsequent fresh processes replayed the entire visit fixture in Ferrule, Wheeltrack, Wheeltrack, Ferrule order. Each must reproduce every reference digest. Wall and process CPU milliseconds cover visit loops including tracing and hashing, after each map’s navigation mesh loads. These are short host measurements with scheduler, JIT and GC variation. Ferrule averaged 9.180 s CPU and 8.839 s elapsed against Wheeltrack’s 8.984 s CPU and 8.953 s elapsed. Individual runs overlap, so these results do not establish a speedup.
