# Breakwater · walking through a packet queue

Watch the amber player's shoulders between [frame 23](after-webgl-23.webp) and [frame 24](after-webgl-24.webp). A6 has just received four heading updates after a 172 ms gap. The earlier build turns 21.21° in that frame. Towline turns 18° and gives the body a few more milliseconds to catch up. The feet land in the same places.

| 60 Hz camera | Waypane | Towline |
| --- | --- | --- |
| First bend, frame 23 | [WebGL](before-webgl-23.webp) | [WebGL](after-webgl-23.webp) |
| First bend, frame 24 | [WebGL](before-webgl-24.webp) | [WebGL](after-webgl-24.webp) |
| By the lighthouse, frame 167 | [Canvas](before-canvas-167.webp) | [Canvas](after-canvas-167.webp) |
| By the lighthouse, frame 168 | [Canvas](before-canvas-168.webp) | [Canvas](after-canvas-168.webp) |

## Continuous walking

The [client](../../../../work/full-game/PrismYard.Server/wwwroot/rival-motion.js) uses the normal 50 ms blend up to 54°. Larger turns between two walking snapshots of the same bot in the same life get enough time to follow the short arc at 1,080°/s. The client computes the duration on packet arrival. Sampling the same pose twice or rendering more frames cannot advance it. The [room](../../../../work/full-game/PrismYard.Server/GameRoom.cs) sets walkYaw only for a moving Breakwater bot with a current controller, an available walking heading and no opponent during play.

The [32 recorded runs](../../wakebend/turns/README.md) cover both teams, eight seats and two approaches. The test confirmed increasing distance at every step of these solo walks. Every third step supplied a 20 Hz pose, with the walking flag set for Towline. The old and new clients matched on every frame under regular delivery and a fixed 70 ms delay. Under queued delivery 133 turns took longer, with up to **8.93 ms** added to the blend. The same turns appear at each refresh rate.

| Display rate | Largest step before | Largest step after | Frames with changed yaw | A6 lag at the 95th percentile, before and after |
| --- | ---: | ---: | ---: | ---: |
| 30 Hz | 42.430° | 36° | 266 of 6,595 | 34.245° → 34.245° |
| 60 Hz | 21.215° | 18° | 494 of 13,158 | 24.334° → 24.334° |
| 120 Hz | 10.607° | 9° | 893 of 26,297 | 24.779° → 27.552° |

Lag measures the angle between the displayed body and the latest received heading. Across all runs the 95th percentile held at 23.174° at each rate. Worst lag increased from **56.431° to 57.525°**. The tradeoff is easiest to see on the first bend at 400 ms. The old body faces 122.00° and the new one faces 129.52° on the way to 108°.

## Client, camera and room checks

The [driver](../../../../qa/towline_burst.py) calls the published DeviceImpacts and RemotePlayers. It repeats delays of 14, 20, 29, 151, 18, 9, 11 and 32 ms, keeping queued packets in order at least 2 ms apart. Each rate runs separately on a simulated clock. These measurements describe replayed delivery and do not measure a physical connection or machine frame rate.

A walkable camera followed A6 in two windows of 36 total instants per renderer. WebGL and Canvas agreed on the actual rig heading, including all aligned samples from the 30 and 60 Hz replays. The 72 occupied frames per build include a matching empty-scene pass. Cameras use match rendering. The eight retained pairs share backgrounds across builds. Control images of a moving human, a stationary bot, acquisition and respawn matched byte for byte on both renderers.

Four [native room runs](../../../../qa/waypane_delivery.cs) covered Classic and Gun Game at fixed 50 ms ticks and alternating 35, 50, 37 and 52 ms ticks. The driver checked the last playing state of each tick. It replaces ephemeral player and round identifiers, omits player names and compares the retained motion fields and impacts. The 1,115 states contained 1,250 confirmed walking poses, 1,959 aiming poses, 125 resting poses and 11 expired bot controllers. All 50 target acquisitions, 65 pulses and 11 fresh bot lives retained immediate headings. All 57,474 sampled tracking poses matched received yaw across the nine clock combinations. In the queued rooms 37 walking turns needed more time. No other actor changed heading. Positions, stride and feedback matched across builds.

Separate probes checked missing and malformed walking flags, a human carrying the flag, bots from another world, crossing ±180°, repeated yaw while acquiring, a simultaneous pulse, reset, respawn and stopping mid-turn. The synthetic 90° turn took 83.33 ms if uninterrupted. Acquiring or respawning 10 ms into that turn still applied the full heading immediately.

## Next check · BREAKWATER-DEPARTURE

The first step out of rest retains its ordinary blend. In the Gun Game run with varying tick intervals, A1 was stationary at 89.91° at 15,173 ms and started walking at −89.98° at 15,223 ms. Both builds showed a 59.96° step on the 60 Hz clock. The [report](burst.json) records the exact sample times under `rooms.departure`. Check this transition separately before changing startup motion. Preserve immediate acquisition and the first pose of a new life.

## Reproduce

From the repository root run `python -B game/qa/towline_burst.py verify` with Python 3.10 or later. It checks the [Waypane](before-burst.json.gz) and [Towline](after-burst.json.gz) logs, photograph digests, trajectory clocks and an independent interpolation calculation. No server is needed to verify the archive.

To capture again, use .NET 10, Playwright, Chrome and Pillow with the publications served separately. Seal replaces the evidence.

```powershell
python -B game/qa/towline_burst.py before --server .local-check/waypane-live --url http://127.0.0.1:5081
python -B game/qa/towline_burst.py after --server .local-check/towline-live --url http://127.0.0.1:7304
python -B game/qa/towline_burst.py seal
```
