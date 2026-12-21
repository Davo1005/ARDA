# ARDA · Lens Return · December 22, 2026

[Open the local comparison](index.html) and choose either team. Compare the two sight pictures after the same 60 px mouse movement to the right. Switch to the centered view or inspect the return from a tab change. The second sequence follows a reload through the knife, UMP-45 and back to the AWP. Click any image for the full canvas.

## What changed

At 3× the camera already magnified the view correctly. Mouse and arrow controls still rotated it at full speed, making small corrections overshoot. [The verified build](https://github.com/Davo1005/ARDA/commit/d4ffac68db1a57b553e54b8e6e07f1fd4a3262d7) routes all three input methods through `turnView` in `client.js`. It divides the rotation by three while the scope is active. This keeps touch drag behavior and ordinary turn rates unchanged. The server, models, reticle geometry, weapon rules, map files and sound defaults are unchanged.

An initial attempt to share the magnification constant through `arena.js` changed the computed world revisions. Packaging caught the mismatch. The final build keeps that renderer byte-identical to [Relay Keys](../relaykeys/README.md). Both clean builds now pass all 24 original revision checks.

## Results from paired clients

| Test | Earlier build | Current build |
|---|---|---|
| [Mouse before](blur-start/summary.json) and [after](blur-end/summary.json) | A 60 px motion sent 0.144 radians with and without zoom. | At 3× the same motion sends 0.048 radians. Ordinary motion still sends 0.144. All 32 moves arrived at the observer. Four real tab switches during reload left zero stale shots. |
| [Arrow keys before](aim-start/summary.json) and [after](aim-end/summary.json) | Both modes rotated at 2.3 radians per second. | Scoped speed is 0.767 radians per second. Ordinary speed is 2.3. Each build ran 28 held turns. Four reload cancellations preserved 4 loaded and 10 in reserve. After manually aiming again, the next shot left 3 and 10. |
| [Touch before](touch-start/summary.json) and [after](touch-end/summary.json) | A 48 px drag at 3× already turned one third as far as at 1×. | All 12 drags preserved their prior angles. Portrait and landscape passed. Delayed releases left the scope closed after the switch. |
| [Projection before](visual-start/summary.json) and [after](visual-end/summary.json) | The reticle was centered. | All 14 reference images matched. In synthetic poses on the packaged map, 672 projected calibration points across 168 frames stayed within 0.63 px. Both motion preferences and both renderers passed. |

The aim, mouse and touch cases covered both teams with ordinary local delivery and 160 ms of added incoming delay. The touch case delayed only the acting player. These are loopback checks. The paired [WebGL](view-webgl/comparison.webp) and [software](view-software/comparison.webp) runs also tested both mouse button release orders against a moving peer. The scope cleared when switching to a knife.

## Release checks

- [Before](baseline/worlds.json) and [after](worlds.json) agree on movement, sight, cover and bot outcomes. Fixed visits had zero contacts across 2,368 samples. Six contacts in 384 pursuits match the prior result.
- [Reload readiness](ready/summary.json), [knife cancellation](immediate/summary.json), [delayed return](lag/summary.json), [21 touch slots](equipment.json), [number keys](number-end/summary.json), [wheel selection](wheel-end/summary.json), [68 seat returns](handoff.json), [six full local 8v8 runs](wss.json) and all five modes passed. Background and footsteps remain off by default.
- The Tokyo movement test sometimes tried to select a hidden team size after a guest entered an invitation. Only the host now chooses the size. The test checks the 1v1 size on both clients. Two fresh runs matched the successful retry. The new touch test also stores viewport sizes as lists so its in-memory and JSON checks use the same type.
- [Both ZIPs](reproduced.json) reproduced byte for byte. [Three isolated recovery checks](recovery.json) preserved ten Ranked profiles and the audio selection. Public hosting, production email, rights clearance and two external players remain outstanding.

Run `python -I -B game/qa/lensreturn_check.py` from the repository root. Add `--port 5081` for the running copy. [Setup on another computer](../../../../context/START-HERE.md) includes the exact game revision and packaging command.
