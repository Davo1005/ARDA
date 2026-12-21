# Breakwater · the first aiming frame

At 5,400 ms the cyan bot on the gangway acquired an opponent. Its old client pose still faced 92.56° on receipt. On the next 60 Hz frame the shoulders and weapon still pointed 80.38° away from the new heading. Waypane draws the received −17.04° on both frames. Its feet follow the same path.

| 640 × 360 view | Kilnrest | Waypane |
| --- | --- | --- |
| C2 receives the turn after 70 ms | [WebGL](before-webgl-lock.webp) | [WebGL](after-webgl-lock.webp) |
| C2 at the next display instant | [Canvas](before-canvas-first.webp) | [Canvas](after-canvas-first.webp) |
| A2 acquires at 13,309 ms in Gun Game | [WebGL](before-webgl-track.webp) | [WebGL](after-webgl-track.webp) |
| A2 returns in a new life | [Canvas](before-canvas-spawn.webp) | [Canvas](after-canvas-spawn.webp) |
| A6 walks past the lighthouse after a queue | [WebGL](before-webgl-pier.webp) | [WebGL](after-webgl-pier.webp) |

## What the client received

Four [room runs](../../../../qa/waypane_delivery.cs) used Classic and Gun Game, each with 50 ms ticks and with repeated 35, 50, 37 and 52 ms ticks. A stationary host received the last playing state in each tick. We kept the player fields and device impacts, dropped names and replaced temporary identifiers with stable seat and round labels. Controller observations stayed separate. The two releases matched on all retained input fields except the new snapYaw flag. It was true only for a current bot with an opponent. All 1,115 human samples and the 11 bot samples with an expired controller had the flag off.

The [browser test](../../../../qa/waypane_delivery.py) passed those states through the published DeviceImpacts and RemotePlayers. It sampled every packet arrival and a 60 Hz display clock. Each run used three delivery schedules. One was immediate and one delayed every packet by 70 ms. The third cycled through delays of 14, 20, 29, 151, 18, 9, 11 and 32 ms. Packets queued behind a late predecessor arrived in order at least 2 ms apart. These clocks simulate delivery. They do not measure a live connection or a hardware frame rate.

| Error from the latest received yaw | Kilnrest | Waypane |
| --- | ---: | ---: |
| Acquisitions off target, per schedule | 50 of 50 | 0 of 50 |
| Worst acquisition | 121.525° | 0° |
| First attack pulses off target, per schedule | 29 of 29 | 0 of 29 |
| Worst first attack with ordinary delivery | 1.091° | 0° |
| Worst first attack after queuing | 18.179° | 0° |
| Tracking samples off target across all display clocks | 13,207 of 16,424 | 0 of 16,424 |
| Respawns off target, per schedule | 0 of 11 | 0 of 11 |

Each schedule included 1,959 received poses with a target and 65 attack pulses. The first observed pulse in a continuous lock came 600–1,400 ms after acquisition. Using a pulse as the trigger would leave the first turn late. Independent short-arc calculations checked every sampled heading. The same position, stride, feedback and other sampled fields produced matching hashes. A separate synthetic probe repeated the same yaw 10 ms into an unfinished turn. Both the quiet and pulse versions snapped to 1 radian, keeping the same 6 cm movement. Human, legacy, release, respawn and round-change controls also passed.

## From packet to picture

The 10 photo pairs show one sampled player from a staged, walkable camera in ArenaView with the match view active. The empty scene was captured at the same instant. The test read the actor’s actual root transform from both renderers. Every photographed heading agreed with the client sample to within 0.00001°. The two walking and two spawn pairs matched pixel for pixel. All backgrounds matched. The retained [measurements and hashes](delivery.json) include the input and output digests for the [old](before-delivery.json.gz) and [new](after-delivery.json.gz) records.

For walking, every third step of the [Wakebend A6 recording](../../wakebend/turns/README.md) supplied a 20 Hz pose. The 237 packets and resulting client motion matched on both releases. Normal and fixed-delay delivery peaked at 6° per display frame. A 172 ms gap let four arrivals bunch up. The latest heading jumped 72° between display samples. The [renderer sweep](../../../../qa/waypane_delivery_sweep.py) confirmed 21.2148° turns at frames 23 and 24, then 18.2260° at frames 167 and 168 on the lighthouse leg. All 84 raster hashes matched across releases, covering 42 frames in each renderer.

An offline trial limited the change after interpolation to 18° per frame. It affected 26 of 717 queued frames, kept the 95th-percentile lag at 24.334° and left the other delivery schedules alone. A 6° limit raised that percentile to 48°. Neither limit ships here. For BREAKWATER-BURST, check a time-based 1,080°/s walking limit on other approaches and refresh rates while retaining immediate aim, generation resets and human controls.

## Reproduce

Run `python -B game/qa/waypane_delivery.py verify` from the repository root with Python 3.10 or later. Offline verification uses the standard library. To regenerate, use .NET 10, Chrome, Playwright and Pillow with separate published and running builds. Seal replaces this archive.

```powershell
python -B game/qa/waypane_delivery.py before --server .local-check/kilnrest-release --url http://127.0.0.1:5081
python -B game/qa/waypane_delivery.py after --server .local-check/waypane-live --url http://127.0.0.1:7304
python -B game/qa/waypane_delivery.py seal
```
