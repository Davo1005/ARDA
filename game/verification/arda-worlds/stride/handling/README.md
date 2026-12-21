# Stride · First-person weapon handling

At Glaze Circuit, the reference client showed the same firearm at rest and halfway through a reload. Its older animated cell belongs to a retired device. All 17 playable firearms now lower into view on equip, turn inward and lift on reload, and respond briefly to an empty magazine. The existing mesh, gloves and sleeves move together. This is a first-person gesture. Individual magazine parts and third-person rigs are unchanged.

| Mid-reload at 960 × 540 | Foldsignal | Stride |
| --- | --- | --- |
| Sidearm | [Before](before-sidearm.jpg) | [After](after-sidearm.jpg) |
| Rifle | [Before](before-rifle.jpg) | [After](after-rifle.jpg) |
| Precision rifle | [Before](before-precision.jpg) | [After](after-precision.jpg) |
| Scoped control | [Before](before-scope.jpg) | [After](after-scope.jpg) |

The pictured WebGL views use the same approach, scene and camera. The three unscoped poses changed on both WebGL and Canvas. The scope hid the weapon throughout the sampled reload and produced identical JPEG bytes before and after on each renderer.

## What changed

The player can recognize six recoil and recovery curves. The shared peak occurs 40 ms after an accepted shot. Camera recoil stays within the previous maximum. Equip does not gate firing and a confirmed shot takes priority over a draw. The server still owns aim, ammo, cadence, damage and hit results.

| Handling | Slots | Relative peak | Recovery | Equip |
| --- | --- | ---: | ---: | ---: |
| Sidearm | 18, 25, 31 | 0.73 | 175 ms | 145 ms |
| Heavy sidearm | 20, 23 | 0.97 | 215 ms | 175 ms |
| Compact | 24, 26, 28, 32, 34 | 0.62 | 160 ms | 160 ms |
| Rifle | 19, 22, 29, 30, 33 | 0.90 | 220 ms | 200 ms |
| Shotgun | 21 | 1.00 | 235 ms | 225 ms |
| Precision | 27 | 0.84 | 240 ms | 240 ms |

## Checks

[The replay report](handling.json) covers both published JavaScript clients with constructed player snapshots and fixed timestamps. The browser modules render into real canvases. This test isolates the view and cue callbacks. It does not measure network latency, speaker output, frame throughput or retune weapon balance.

- At 640 × 360, all 21 resting views matched across clients, including four knives. All 17 firearm views changed during draw, turn, seating lift, dry action and empty-triggered reload. Reduced motion kept the resting views and the camera still.
- Sampled reload poses agreed at 30, 60 and 144 simulated updates per second and at equal progress with an 800 ms test duration and the 1,200 ms default. Completion, knife interruption, rejoin and respawn returned to the expected poses. The central 16 × 16 pixels stayed clear in the sampled overlays.
- Accepted shot origins reprojected to within 0.001 px of the rendered muzzle, including an equip and shot in one update. Replaying a lower sequence followed by the previous high value caused a second kick on 17 firearms before and zero after. A Gun Game promotion preserved the credited hit and trace while removing the old launch from the new firearm.
- Magazine counters are local to the equipped slot. The reference missed one local and one remote pair of empty and reload-complete callbacks. It also emitted two false callbacks on equipping a previously used magazine. The new client emitted each expected pair once and none on that switch. The existing Wickflash regression separately passed 34 HUD conditions with 36 audio and 59 trace callbacks unchanged.

## Replay

Run from the repository root. The offline check needs Python only. Collection also uses Playwright, installed Chrome, and two isolated running packages. Substitute the current loopback URLs for the example ports. The reference was Foldsignal at `3cb10deec`.

```sh
python -B game/qa/stride_handling.py verify
python -B game/qa/stride_handling.py --out .local-check/stride-views collect http://127.0.0.1:7350 http://127.0.0.1:7351
python -B game/qa/wickflash_signal.py http://127.0.0.1:7350 http://127.0.0.1:7351 .local-check/stride-signal
```
