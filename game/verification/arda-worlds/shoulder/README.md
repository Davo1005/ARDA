# Shoulder · December 21, 2026

[Compare the first visible frame](index.html) · [The delayed client's view](room-new/comparison.jpg) · [Game commit](https://github.com/Davo1005/ARDA/commit/f7f74ce3f851f3a39a9f05f4d31210e6a8e83d87) · [Previous build](../sightline/README.md)

## What changed

The observer used to draw a moving opponent's tracer at the next server position while the body was still moving toward it. This could leave a gap between the muzzle and the trace. The browser now takes the origin once from the pose it presents after horizontal and vertical interpolation. The shot stays in place when the player turns or changes weapons. The server still owns spread, ammunition, damage and the destination.

[client.js](../../../work/full-game/PrismYard.Server/wwwroot/client.js) connects [MovementView](../../../work/full-game/PrismYard.Server/wwwroot/movement-view.js) to [LongEmitterFeedback](../../../work/full-game/PrismYard.Server/wwwroot/long-emitter-feedback.js). The first draw can update the origin only for the same source, spawn, slot and pulse. A missing peer, a radio in hand, a later shot or a delay of at least 85 ms leaves the fallback point intact. When a shot and a switch between firearms arrive together, the original receipt supplies the fallback gun and skin. The existing acceptance rule still requires an active firearm. The special case of a first-ever receipt arriving after switching to a knife is outside this change.

The Signal model also had small gaps at the left elbow and wrist on the XM1014 and AWP. [The hand rig](../../../work/full-game/PrismYard.Server/wwwroot/long-hand-pose.js) now draws both grips inward together if the support hand is outside reach, with one millimetre of slack. This calculation runs once per cached rig. The largest measured joint gap dropped from 1.804 mm to below 0.001 mm.

## Evidence

- [Old](before/rig.json) and [new](after/rig.json) packaged JS ran 3,528 pose samples per version across both teams, three outfits and 21 slots. This covered 1,008 reload checks, 1,008 delayed or reset states, 198 glove intersections, and 612 launches from 17 firearms. The quarter-turn test previously showed up to 1.184 m of separation. Every new projection started at the measured tip. [2,520 switch round trips](swaps.json) also passed.
- [Before](before/checks.json) and [after](after/checks.json) compare 64 controlled views at 8 and 32 ms. The accepted shot and its source position come from a native occupied room. The side camera and preceding pose are scripted. The test checks the same position on the next draw, the endpoint, single audio cues and expiry. The four retained image pairs show M4A4 and AWP running and turning on WebGL. Canvas checks use the same camera.
- [Old Harbor](room-old/summary.json) and [new Harbor](room-new/summary.json) are separate two-browser games. During a moving shot the test measures the tip from the actual WebGL hand matrix and compares it with the tracer. With no artificial delay the gap fell from 11.56 cm to zero. With a 150 ms incoming delay it fell from 17.86 cm to zero. [Another four rooms](repeat/summary.json) at 0, 75, 150 and 240 ms confirmed the fix. All 2,317 observed draws across the six updated rooms matched delivered stance, weapon, ammunition and shot state. These are loopback measurements. Emulated delays do not establish real network behavior.
- [Five modes and 15 lobby returns](matches.json), [34 paired weapon states](weapons.json), [first-person motion](motion.json), [364 cover views](cover.json) and [ordinary play and sound](ordinary.json) passed. Ambience and steps start silent. Saved choices persisted.
- [Native tests](worlds.json) checked all 24 maps and both teams. The 384 spawns, 150 cover checks, 3,072 opening races, 2,211,840 moving visibility checks, 384 pursuits and 30 bot rounds retained the previous results and movement speeds. Four short wall contacts resolved within 0.45 seconds.

## Release status

The first local WSS rehearsal failed during the Yerevan two-client exercise after profile verification. The traceback was truncated and the cause is unresolved. [Eight consecutive reruns](wss.json) passed HTTPS, sign-in after restart, reload recovery and full 5v5 and 8v8 WSS rooms. Added step and frame diagnostics for future failures. Retain this item for the freeze and external network checks.

The [player](player.json) and [internal server](internal-server.json) ZIPs were built separately. All 3,141 extracted player files matched the archive. Both local ports served the 1,249 expected player assets. The internal version served 1,244 after film exclusions. Only four browser files changed. No server code, maps, sounds, account data or gameplay rules changed. The ZIPs are stored locally under `../ARDA-Verified-f7f74ce/`. Public hosting, live mail, [media clearance](media.json) and physical devices are still outstanding. No public deployment occurred.

## Repeat from the repository root

Use Python 3.10+ with assertions enabled. Omit the port for the offline check. Browser and native replays require .NET 10 SDK, Node 24, Chrome, Playwright, Pillow, OpenSSL 3 and Python websockets 15. Supply the original extracted builds to compare the recorded receipts. Use fresh output directories. Keep the ZIP and its verification.json together. A rebuild receives its own receipt.

```powershell
python -I -B game/qa/shoulder_check.py --port 5081
python -I -B game/qa/verify_web_package.py --commit f7f74ce3f851f3a39a9f05f4d31210e6a8e83d87 --checkpoint shoulder
python -B game/qa/dispatch_stage.py --commit f7f74ce3f851f3a39a9f05f4d31210e6a8e83d87 --checkpoint shoulder --out .local-check/shoulder-internal-repeat
node game/qa/shoulder_peer.mjs .local-check/sightline/player .local-check/earlier-peer.json --before
node game/qa/shoulder_peer.mjs .local-check/shoulder/player .local-check/current-peer.json --after
python -B game/qa/shoulder_trace.py .local-check/sightline/player .local-check/earlier-frame --before
python -B game/qa/shoulder_trace.py .local-check/shoulder/player .local-check/current-frame
python -B game/qa/shoulder_room.py .local-check/sightline/player .local-check/earlier-room --receipt game/verification/arda-worlds/sightline/player.json
python -B game/qa/shoulder_room.py .local-check/shoulder/player .local-check/current-room --receipt game/verification/arda-worlds/shoulder/player.json --delays 0 75 150 240
python -B game/qa/crossing_wss.py ../ARDA-Verified-f7f74ce/internal-server .local-check/shoulder-wss.json --checkpoint shoulder
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 .local-check/shoulder/player .local-check/shoulder-moves --candidate-release game/verification/arda-worlds/shoulder/release.json
python -B game/qa/roundtrip_chase.py .local-check/safestop-final/zip-fresh/game .local-check/shoulder/player .local-check/shoulder-pursuit
```

For the other client checks reuse [Sightline's commands](../sightline/README.md) for firearm_views, sightline_motion, threshold_cover and frontdoor_lobby with the Shoulder extraction.
