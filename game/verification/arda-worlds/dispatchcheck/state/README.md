# Server state and socket costs

The harness loads the Safestop R4 server DLL, checks its SHA-256 and exercises four in-process Coil Market rooms. A frozen room clock holds input time at 1,250 ms. Each public case has no marker. Each split case adds one cyan ping through the server command path. Team membership, marker scope and exact bytes are checked against the real broadcast for every seat. Public readers share one byte array. The split keeps distinct arrays for the two teams.

## Results per broadcast

The columns below show median microseconds and managed bytes. All rows cover the **whole room**, including both encodes when split.

| Room | Prepare | Encode | Broadcast | Roster alone | Empty envelopes |
|---|---:|---:|---:|---:|---:|
| 1v1 public | 0.66 / 1328 | 6.80 / 3312 | 8.34 / 5288 | 4.98 / 2080 | 2.34 / 1576 |
| 1v1 split | 0.61 / 2080 | 13.55 / 6752 | 14.94 / 9560 | 4.48 / 2080 | 4.49 / 3280 |
| 8v8 public | 1.29 / 5472 | 36.39 / 15480 | 39.98 / 22232 | 33.37 / 14248 | 2.03 / 1576 |
| 8v8 split | 1.54 / 6224 | 73.89 / 31088 | 77.40 / 38744 | 34.00 / 14248 | 4.57 / 3280 |

- **Prepare** calls the server’s mark, timed effect, impact, player, zone and audience-specific ping snapshot methods. It includes pruning.
- **Encode** calls the real `SerializeState` on prepared objects. It includes the envelope, room metadata, score and history preparation, `JsonSerializer.SerializeToUtf8Bytes` and output arrays.
- **Broadcast** measures the original periodic broadcast plus a synchronous drain of each recipient queue. It includes grouping and fan-out. These three medians are independent observations.
- **Roster alone** serializes the full player array once with `JsonSerializer`. **Empty envelopes** runs the same server encoder with the roster omitted from its contents. Both help locate cost. Neither is a valid replacement for the server’s normal output.

## Private split-room trial

The optional test serializes each public player once using a reusable 32 KiB initial buffer, an ordinary `Utf8JsonWriter` and one reusable range per seat. A private converter immediately writes those serializer-produced ranges into each of the two real envelopes. It never copies private markers into the shared roster. This keeps one independently owned final byte array per audience. The code checks byte equality for both recipients before timing. It clears the scratch buffer between iterations. Initial setup costs and retained capacity are excluded.

| Split room | Standard encode | Trial encode | Time change |
|---|---:|---:|---:|
| 1v1 split | 13.55 / 6752 | 9.92 / 7376 | -26.8% |
| 8v8 split | 73.89 / 31088 | 43.39 / 36080 | -41.3% |

In 8v8 the roster alone accounted for 13,906 of 14,650 public JSON bytes. Reusing individual encodings cut median split encode time by 30.50 µs but added 4,992 allocated bytes per split broadcast. The whole broadcast and socket figures above and below still use the shipping serializer.

The next experiment should encode the whole public roster once per split broadcast. Keep both envelopes separate, use only the current serializer's own bytes and require exact agreement for both audiences. Limit scratch lifetime to the room lock and clear references before reuse. Compare allocations as well as CPU before adopting this change. No changes to public-only broadcasts, packet privacy rules or game code are included here.

## Sending one text frame

The harness invokes the published private `GameConnection.SendAsync`, including traversal of the real outbox, state flags, linked cancellation, send deadline and WebSocket framing. The sink is a managed server WebSocket writing into a preallocated memory stream, with compression negotiation off. Each sample drains 32 prepared packets through one reader and checks all 32 frame payloads. Per-frame results amortize one sender invocation over that batch. Setup, enqueue, validation and reflection binding are excluded.

| Room | Audience | JSON bytes | µs / allocated bytes per frame |
|---|---|---:|---:|
| 1v1 public | both | 2484 | 0.47 / 516.25 |
| 1v1 split | cyan | 2612 | 0.47 / 516.25 |
| 1v1 split | amber | 2484 | 0.40 / 516.25 |
| 8v8 public | both | 14650 | 0.74 / 516.25 |
| 8v8 split | cyan | 14778 | 1.50 / 516.25 |
| 8v8 split | amber | 14650 | 0.72 / 516.25 |

The server allows compression on qualifying large public messages and disables it for the marked cyan frames. The other team receives an empty ping array. No actual compressor, TCP connection, browser, TLS or backpressure runs here. All frames complete on the measuring thread. These figures describe the synthetic send path only.

## Repeat

[Report](report.json) includes the DLL hash, runtime, frame sizes and flags, and timing ranges. The harness uses the existing friend assembly name. It measures current-thread managed allocations and stopwatch elapsed time. After 80 warmups per room operation, seven batches of 192 calls alternate test order. Each socket has three warmup batches and seven measured batches. Figures can vary with system load. Use the repository root, .NET 10 SDK and the original publication.

```powershell
$pkg = (Resolve-Path .local-check/safestop-r4).Path
$art = (New-Item -ItemType Directory -Force .local-check/dispatch-final/state).FullName
dotnet build game/qa/StateCostChecks/StateCostChecks.csproj -c Release "-p:GameDir=$pkg" --artifacts-path "$art/artifacts" -o "$art/app"
$env:DOTNET_TieredCompilation = '0'
dotnet "$art/app/BotNavigationChecks.dll" "$pkg" "$art/repeat.json"
```

Pass `--smoke` after the output path for a single cheap correctness pass. Leave it off for timing.
