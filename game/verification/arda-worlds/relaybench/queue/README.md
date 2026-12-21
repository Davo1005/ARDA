# Relaybench · Player outbox

**The slow reader kept both pulse boundaries.** In a two-seat room, ten ticks and two accepted pulses produced 12 packets for an immediately draining reader. The other reader waited for all ten ticks. Its five packets were exactly as follows.

| Room clock (ms) | Shooter pulse sequence | Packet |
| ---: | ---: | --- |
| 150 | 0 | Latest tick before pulse 1 |
| 150 | 1 | Pulse 1 |
| 400 | 1 | Latest tick before pulse 2 |
| 400 | 2 | Pulse 2 |
| 500 | 2 | Latest tick after pulse 2 |

The harness references the published Safestop R4 server DLL and checks its SHA-256 against the loaded assembly. It uses the server's existing friend assembly name. The room runs in process with a stopped clock advanced in 50 ms steps. Both pulses go through `GameRoom.Apply`. The queue tests below use the same assembly, synthetic payloads and controlled reader schedules. There are no sockets, live players or elapsed-time throughput claims.

## Pressure, completion and return

- At the 32-entry limit, an unread periodic tail could still be replaced. A write needing a new entry sealed the queue, preserving the accepted prefix. Cancellation left the next wait usable. Graceful close woke a waiting reader. Neither close path accepted further writes.
- One paused `ReadAllAsync` iterator held an already-delivered packet while the producer sent ticks at 20 Hz and four ordered packets after every fifth tick. Six bursts sealed 30 entries. At simulated 1,750 ms the latest tick and the first ordered packet filled the queue. The second ordered packet triggered overflow. The iterator kept its original packet and drained all 32 queued packets in order. The other 31 readers drained immediately and received all 2,232 copies over 40 ticks. This threshold depends on the specific traffic pattern.
- A room seat with a full, closed queue was held and returned through the server's normal seat methods. The new reader got a welcome before state, with no inherited overflow flag. The detached reader drained its own 32 entries without closing the new reader. A separate forced collection released one overwritten and two drained payloads while their empty queue stayed live.

## Synthetic managed allocations

Each row covers 32 independent player queues over 120 simulated seconds. All readers drain together at the indicated interval. The burst is four ordered packets after every fifth tick. It models extra ordered traffic, without assuming that every tick carries an action.

| Drain interval | Burst | Delivered | Ticks coalesced | Peak entries per queue | Allocated B/s across all queues |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 50 ms | 0 | 76,800 | 0 | 1 | 15,360 |
| 500 ms | 0 | 7,680 | 69,120 | 1 | 1,536 |
| 50 ms | 4 | 138,240 | 0 | 5 | 27,648 |
| 500 ms | 4 | 76,800 | 61,440 | 10 | 15,360 |
| 1,000 ms | 4 | 76,800 | 61,440 | 20 | 15,360 |

A four-second simulated warmup precedes three repetitions per schedule. The single-thread loop shares prebuilt byte arrays and compares every delivered reference with an independent expected sequence. All repetitions measured 24 managed bytes per delivered entry with `GC.GetAllocatedBytesForCurrentThread`. The report uses the minimum measured total for the derived rates. Serialization, payload construction, connection tasks, compression, network delays and async wakeups are outside this allocation measurement.

The most demanding tested schedule allocated 27,648 B/s. Prioritize measuring shared serialization and send overhead before adding pooling complexity. Any future trial reusing entry objects should clear payload references on read and preserve the existing lock, bounded capacity and pulse barriers.

## Reproduce

Use the repository root, .NET 10 SDK and the same published package. Two runs in separate .NET 10.0.14 x64 processes produced identical [reports](report.json). Allocation sizes can vary by runtime.

```powershell
$pkg = (Resolve-Path .local-check/safestop-r4).Path
$art = (New-Item -ItemType Directory -Force .local-check/relaybench-final/outbox).FullName
dotnet build game/qa/OutboxChecks/OutboxChecks.csproj -c Release "-p:GameDir=$pkg" --artifacts-path "$art/artifacts" -o "$art/app"
dotnet "$art/app/BotNavigationChecks.dll" "$pkg" "$art/repeat.json"
Get-FileHash "$art/repeat.json",game/verification/arda-worlds/relaybench/queue/report.json
```
