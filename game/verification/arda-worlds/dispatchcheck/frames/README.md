# Single-frame cost on one and sixteen sockets

Coil Market, 8v8, Safestop Windows server. This is an in-memory .NET loopback test. It opens no network listener and creates no accounts. The [recording](results.json) contains byte counts and timing totals. No payload or proof leaves the process.

**Keep the 15-bit server window for this workload.** The 14-bit median was close to 15 bits, with overlapping ranges. Smaller windows increased both frame size and send time. At 10 bits the frame used nearly four times the bytes of the 15-bit frame. The privacy fallback remained uncompressed.

| Server window | Frame bytes | One socket, µs/send | 16 sockets, µs/send | Median managed bytes/send |
| --- | ---: | ---: | ---: | ---: |
| Plain public state | 18,686 | 0.377 | 0.409 | 0 |
| 15 bits | 2,217 | 47.936 | 48.337 | 80 |
| 14 bits | 2,221 | 47.832 | 47.452 | 80 |
| 13 bits | 2,329 | 50.449 | 50.286 | 80 |
| 12 bits | 2,342 | 53.517 | 52.932 | 80 |
| 11 bits | 2,493 | 61.413 | 60.856 | 80 |
| 10 bits | 8,309 | 158.392 | 157.205 | 80 |
| Private marker on a 15-bit socket | 18,817 | 0.604 | 0.707 | 0 |

At 20 identical public updates per second to 16 sockets, the measured 15-bit difference would add about 15.3 ms of synchronous send time per second. A live game also sends event-driven updates. Measure those rates and the I/O path before attributing differences in total CPU to deflate alone.

## Scope

- A native room with 16 fixture players generated a public state after movement and fire. All players received identical bytes. The test also captured a real state with a private team marker. Only the public state was eligible for compression under `GameConnection.MessageFlags`. The private state, a long synthetic welcome, an unknown packet and a short state all used plain frames even over deflate-capable sockets.
- Each server `WebSocket.CreateFromStream` wrote to its own preallocated memory sink. A fresh client peer decoded the first and final frame independently and verified the content. Fallback frames were checked for a clear RSV1 bit and exact payload bytes. Server context takeover was disabled throughout.
- Six timed passes alternated forward and reverse order. Each cell used 2,048 sends per pass in total, either on one socket or round-robin across 16 independent sockets. Every send completed synchronously. Results use median elapsed microseconds per send. The timed section includes message flags, WebSocket framing, compression where enabled and copying into the sink.
- Managed allocation covers the current thread during the timed loop. Connection setup, native zlib buffers, state serialization, peer decoding, TLS, network writes, queueing and concurrent workers are outside that measurement. One repeated state cannot predict results for an entire match. Fresh runs use a newly generated state and may vary in byte count.

## Reproduce

From the repository root, use Python 3.10 or later for offline verification of the recording digest, 96 passes and medians. The independent .NET probe requires the .NET 10 SDK and the same trusted Safestop R4 Windows publication. Its assembly name follows the existing friend assembly convention for internal server types.

~~~powershell
python -I -B game/qa/FrameCostChecks/verify.py
$f = 'game/qa/FrameCostChecks'
$t = '.local-check/dispatch-final/frames'
$s = (Resolve-Path .local-check/safestop-r4).Path
dotnet build $f -c Release --artifacts-path "$t/artifacts" "-p:GameDir=$s"
$probe = "$t/artifacts/bin/FrameCostChecks/release/BotNavigationChecks.dll"
dotnet $probe $s verify
dotnet $probe $s "$t/replay.json"
python -I -B game/qa/FrameCostChecks/verify.py "$t/replay.json"
~~~

The `verify` argument runs only warmups and interoperability checks. For the timed replay, leave other benchmarks idle. The verifier prints the median and range across six passes per setting. The raw report uses zero for plain sockets and a separate `privateFrame` flag for the team marker.
