# Roundtrip · 16 players on one local server

The new server sent **90.1% fewer bytes** in one timed 8v8 game. CPU time increased **81.4%**. Reserve capacity for this cost when sizing the host and repeat under external load. Each measurement used a separate local server process on the same Windows computer. The sustained runs overlapped, so these CPU figures describe the observed cost on this machine.

| Casual · Coil Market | [Trigger](full-before.json) | [Roundtrip](full-after.json) |
| --- | ---: | ---: |
| Time from play to draw | 90.014 s | 90.004 s |
| State messages per seat | 1,881 | 1,882 |
| Sum of incoming bytes across 16 sockets in MiB | 512.710 | 50.703 |
| Incoming bytes for one seat | 33,600,966 | 3,322,896 |
| Decoded payload for one seat in MiB | 32.04 | 32.10 |
| Server CPU milliseconds per elapsed second | 63.53 | 115.27 |
| Shots accepted / requested | 80 / 80 | 80 / 80 |

Sixteen temporary verified profiles joined both teams. Each fired five times toward the edge to preserve a 0–0 timeout. All 16 readers received the same ordered states within each run. The rematch started with weapons ready. Byte counts come from incoming transport callbacks in the playing window and include WebSocket framing. Connection setup, HTTP, TCP/IP overhead and TLS are excluded. There were no bots in this test.

## Movement and team visibility

Three short trials per version covered Casual, Gun Game and Casual again. Players moved and fired 48 shots in each. The 95 shared states arrived in order, and the team marker reached exactly eight teammates. In [Roundtrip](after.json) 15 connections negotiated compression. The last seat declined and received the same game updates. Median per-seat bytes divided by the uncompressed seat were 0.1195, 0.1217 and 0.1189. [Trigger](before.json) ran with all 16 uncompressed.

[The server](../../../../work/full-game/PrismYard.Server/GameConnection.cs) offers per-message compression for requested team sizes of three and above. It disables server history across messages. Only state envelopes of 4,096 bytes or more with an empty team marker list qualify. Keep welcome data, return proofs, team markers and console replies out of compression. Revisit this filter when adding fields or changing serializers. See [ASP.NET Core WebSocket compression](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/websockets?view=aspnetcore-10.0#compression).

## Browser sample

A separate [Chrome run](browser.json) used one active player, 15 bots and the same map in Gun Game. Order was Trigger, Roundtrip, Roundtrip, Trigger. On the 800 × 450 canvas the median callback interval was 17.6 ms throughout. The 95th percentile was 18.1–18.3 ms. Median CPU submission time was 1.3, 1.4, 0.6 and 0.5 ms. These short runs do not establish GPU cost or frame delivery on other devices. External WSS, packet loss, interpolation during stalls, concurrent rooms and host CPU headroom remain open.

## Reproduce

Use two Windows publications, a separate throwaway data directory and Python with Playwright, Chrome, psutil and websockets 15.0.1. Set BEFORE and AFTER below to publication directories. Each tool launches its own loopback server. The plain flag checks the previous server's response to a normal offer.

```text
python -B game/qa/roundtrip_wire.py BEFORE before.json --plain
python -B game/qa/roundtrip_wire.py AFTER after.json
python -B game/qa/roundtrip_match.py BEFORE full-before.json --plain
python -B game/qa/roundtrip_match.py AFTER full-after.json
python -B game/qa/roundtrip_browser.py BEFORE AFTER browser.json
```
