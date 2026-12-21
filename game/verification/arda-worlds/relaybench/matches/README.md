# Two simultaneous 8v8 rooms over full rounds

[Window reports](report.json) · [Timing samples](samples.json.gz) · [ZIP manifest](../../safestop/distribution/verification.json) · [Queue isolation](../queue/README.md)

Eight 90-second Casual rounds in Coil Market reached a 0–0 timeout. Both teams in every room received all 384 accepted shots in order. On every restart the 16 feeds agreed on the new round and match. The weapon was ready with 12 rounds loaded and 24 in reserve. The archive installation was unchanged.

## Recorded trials

Each row covers two simultaneous rooms on the same server. Compressed is the number of sockets out of 16 in **each** room that negotiated per-message deflate. Context takeover on the server stayed off. One player used plain frames even in the mixed case. Each pair of rooms opened new connections using the same 32 independent disposable accounts. One new round was started after each pair, and only its initial state was checked.

| Run | Compressed | Seconds | MiB/s | CPU cores | Allocated MiB/s | Peak MiB | GC pause ms | Shot p95 ms | Sender drift p95 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 15 | 90.01 | 2.37 | 0.571 | 12.43 | 158.5 | 125.2 | 14.94 | 14.03 |
| 2 | 0 | 90.01 | 14.18 | 0.307 | 13.41 | 163.1 | 105.6 | 6.95 | 12.92 |
| 3 | 0 | 90.06 | 14.17 | 0.361 | 13.36 | 144.8 | 146.8 | 9.38 | 13.73 |
| 4 | 15 | 90.07 | 2.35 | 0.801 | 13.34 | 145.2 | 189.5 | 21.12 | 14.16 |

The mixed runs received **2.36 MiB/s** in total against **14.17 MiB/s** for plain frames, an 83.3% decrease. The process averaged 0.686 and 0.334 logical cores respectively. Shot p95 came to 19.74 and 8.15 ms. Repeating the conditions in reverse order helps identify variance. Native map QA used the same machine during run 1 and part of run 2. Runs 3 and 4 followed its completion. CPU time covers the server process alone. The clients, host scheduler and competing processes still affect timing. Do not infer a public room limit from these samples.

## What was measured

Each player moved, sprinted, crouched, jumped three times, fired 24 shots away from the other team and completed three reloads. There were no bots. Movement, jump and pulse included the last state timestamp. Readers compared the full ordered sequence of shot-bearing states by digest for each room. They checked final ammo, stance transitions, round identity, both rosters and rematch readiness. Ordinary periodic states may coalesce. The [shorter trials](../pairs/README.md) include team-only markers and denser bursts. The two schedules have different firing rates.

* Incoming throughput sums client WebSocket traffic including framing and excludes setup, TCP/IP and TLS. The clock starts once both rooms are playing and ends when the final reader sees the result. Shot latency runs from submission until the last of 16 clients sees that pulse. Sender drift measures lateness relative to the schedule. Reported p95 uses nearest rank over the combined observations.
* A test-only .NET startup hook sampled process-wide counters at approximately 250 ms intervals. Its thread and small allocation cost are included. The sample span and longest interval are in the report. Allocations are the delta in total managed bytes, including short-lived objects, divided by sample time. Collection counts cover generations 0 through 2. Pause is cumulative GC pause time during the trial. Peak memory is the highest sampled working set during the command schedule.
* Pending work is the .NET thread pool queue at each sample. The highest observed count was 8. Short bursts can fall between samples. Lock contention counts span all monitored locks in the process. [PlayerOutbox tests](../queue/README.md) use an independent controlled clock for exact per-player queue ordering, allocation and overflow behaviour. No live outbox lengths were collected.

## Reproduce

Use a trusted copy of the private ZIP and its adjacent verification record, Windows, .NET 10 SDK, Python 3.10+, Chrome, Playwright, psutil and websockets 15.0.1. Run from the repository root. The temporary server uses isolated local storage and loopback mail. The hook is supplied only to that child. The registration pause respects the local quota. Allow time for four consecutive 90-second trials.

```powershell
$work = ".local-check/relaybench-rerun"
dotnet build game/qa/RelayCounters -c Release --artifacts-path "$work/artifacts" -o "$work/counters"
if ($LASTEXITCODE -ne 0) { throw "Counter build failed" }
python -B game/qa/relaybench_matches.py PATH/verification.json "$work/counters/RelayCounters.dll" "$work/games.json"
if ($LASTEXITCODE -ne 0) { throw "Room trial failed" }
python -I -B game/qa/relaybench_matches_verify.py --pack "$work/games.json" --folder "$work/report"
```

The archived results can be checked offline with `python -I -B game/qa/relaybench_matches_verify.py`. The script validates counts and recomputes rates and latency summaries from timings. It has no account credentials or packet bodies. Ordering, ammo and matching restart states were asserted while the game ran.
