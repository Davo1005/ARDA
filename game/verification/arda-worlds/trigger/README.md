# Trigger · ARDA gameplay preview

[Start a local game](http://127.0.0.1:5081/?world=tokyo) and try the default rifle with **Space** held. The first primary click captures the mouse. After that, hold the primary button to fire. Switch to **2** for a single shot per press. **R** loads a magazine. **K** changes to a knife and cancels reloading. After the last round, release and reload or press once to start reloading. No firing resumes until a fresh press.

The readout shows the fire mode and accuracy state. Standing still gives a centered opening shot. Crouch and stop to brace. Movement, sprinting and jumping increase spread. The server selects the result and sends the impact position. Bots use the same magazine, timing and shot rules. The [17 profiles](../../../work/full-game/PrismYard.Server/FirearmProfile.cs) are game tuning choices. They introduce no additional models, sounds or real-world equipment data.

| Earlier | Current |
|---|---|
| ![Rifle before](room/before-automatic.jpg) | ![Automatic rifle](room/after-automatic.jpg) |
| ![Sidearm before](room/before-single.jpg) | ![Single shot sidearm](room/after-single.jpg) |

[Windows preview, launcher and rollback](distribution/README.md)

## Results

* [Native combat](combat/README.md) exercises ten automatic and seven single-shot firearms, four knives, 441 cooldown pairs, 666 depletion shots and damage at four distances. The same code handles opponents, cover, bot shots and misses.
* [Player input](input/README.md) exercises pointer lock and keyboard with two real profiles, interrupted firing, empty magazines and switching. On a 700 CSS pixel wide window the reload control grew to 106 pixels tall without clipping.
* [Two-player comparison](room/README.md) records four accepted shots in an 813 ms hold. With 100 ms added to the shooter's inbound callbacks, three were accepted. A sidearm fired once in both cases. These room shots were misses. The native suite checks hits. The delay simulates delivery to one client. Packet loss and Internet conditions remain unmeasured.
* [Two reconnects](return.json) recovered the same seat after a reload of the page during automatic fire and then during a magazine change. The first stopped the burst after two rounds. The second cancelled the reload at 10/24. A fresh reload ended on 12/22.
* [Movement replay](movement.json) matched every non-assembly field of the [Stride report](../stride/movement/movement.json) on the Trigger server. This includes all 24 maps, both teams, 3,840 spawn jumps, 1,920 ramp crossings, 2,368 fixed bot visits, 384 pursuits and 286 directed paths. All pursuits arrived, with the six previous wall contacts still recorded.

## Performance

[Four alternating pairs](cost.json) each used an isolated Windows server, Chrome and two local profiles. The foreground tab fired four separate shots 510 ms apart. Capture ran for about 2.5 seconds including recovery. Each build accepted four. The table gives medians across those short runs. Other tests shared the machine, so CPU and memory values are provisional.

| Metric | Stride | Trigger |
|---|---:|---:|
| Received application bytes per WebSocket message | 2,591 | 2,699 |
| Server CPU ms per second | 66.7 | 75.3 |
| Foreground browser task ms per second | 77.9 | 84.8 |
| Server resident MiB | 108.2 | 107.8 |
| Used JS heap MiB at sample end | 242.5 | 205.4 |
| Median animation callback interval, ms | 17.60 | 17.55 |
| 95th percentile callback interval, ms | 18.20 | 18.15 |

Counted application payloads exclude protocol headers and compression. Callback intervals describe browser scheduling. Measure physical GPU and input-to-display latency separately. Repeat the network test with a full room before freezing the build.

## Reproduce

The [manifest](release.json) identifies the preceding Git revision and the local test DLL. The [clean build](portable.json) used 1,326 inputs. The local player ports served matching copies, with 1,151 asset requests per port. Both versions used the same map revisions.

```powershell
python -I -B game/qa/trigger_smoke.py
python -I -B game/qa/trigger_smoke.py --url http://127.0.0.1:5081
python -I -B game/qa/trigger_room.py verify
python -B game/qa/trigger_input.py verify
node game/qa/stride_camera.mjs
python -I -B game/qa/verify_web_package.py --commit HEAD --checkpoint trigger
```

Use the matching checkout, Python 3.10+, Node 22+ and the .NET 10 SDK. For new samples install Playwright, Chrome, psutil and the other test dependencies named in the linked checks. Use separate Windows publish directories. The live tests below use disposable account data.

```powershell
python -B game/qa/trigger_return.py .local-check/trigger-r1 .local-check/return.json
python -B game/qa/trigger_cost.py .local-check/stride-r1 .local-check/trigger-r1 .local-check/cost.json
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 .local-check/trigger-r1 .local-check/trigger-movement
```

The last command compares the pre-physics checkpoint to this server. Compare its output against Stride, excluding only the assembly identifiers. The [release checklist](../../../../tasks/engineering/release-dec24.md) tracks public hosting, sign-off, the release candidate and remaining work.
