# Continuity · Reading a reload at cover

Roundtrip R2 and Continuity R3, Chrome 159, 640 × 360. Both builds ran under disposable loopback servers. All players were fixture actors.

| Reload midpoint | Roundtrip | Continuity |
| --- | --- | --- |
| Rosevault side view, WebGL, 3× | ![Previous side view](before-webgl-edge-19-x3.jpg) | ![Raised two-handed grip](after-webgl-edge-19-x3.jpg) |
| Rosevault side view, Canvas, 1× | ![Previous wide view](before-canvas-edge-27-x1.jpg) | ![Raised rifle](after-canvas-edge-27-x1.jpg) |
| Rosevault corner, WebGL, 3× | ![Previous sidearm](before-webgl-north-18-x3.jpg) | ![Raised sidearm](after-webgl-north-18-x3.jpg) |
| Salt Archive aisle, Canvas, 3× | ![Previous distant view](before-canvas-witness-27-x3.jpg) | ![Raised grip at a distance](after-canvas-witness-27-x3.jpg) |

## Result

- All 84 visible reloads previously matched the ready pose pixel for pixel. At the same midpoint they now change 129–11,748 pixels. Isolating the prop from the hands gave 19–4,600 visible weapon pixels at rest and 27–6,249 at midpoint.
- The eight completely blocked views still showed zero body or prop pixels. The eight reduced-motion comparisons preserved the original pose. Of 764 static frame pairs, 568 matched exactly. Only the 84 lifted poses, their 84 prop-hidden controls and 28 crouched reloads differed.
- Ten continuous snapshot sequences also checked the remote motion sampler and shot feedback. Shot origin, destination, cue names, start, knife switch, restored weapon and completed reload matched. Repeated 3× → 1× → 3× at reload and knife switch restored the same scoped pixels. A separate 1× → 3× → 1× check returned the same reload image in each static case.
- In one interleaved CPU sample, median cached pose time rose from 6.20 to 7.08 µs at rest and 6.80 to 7.95 µs at midpoint. Both modules used the same floor, actor data and warm rigs. Timings include 12 batches per condition after four warmups, 64 passes through 17 slots per batch, reversing order each batch. The ranges overlap. This measures joint transforms only and excludes drawing, networking and cold rig assembly.

## Method and limits

The existing occupied room harness replays 23 cases. Rosevault’s north corner covers all 17 firearms. The actor turns 1.15 radians in the side view. Salt Archive supplies an observer in the aisle and a second observer behind solid cover. The latter three cases each cover slots 19 and 27. The observer has slot 27 for both zooms. Two north cases repeat with reduced motion. Each case runs on WebGL and forced Canvas.

The room accepts a pulse and reload, supplies remaining time, then cancels on knife equip. Re-equipping and reloading to completion provides the final state. Static comparisons freeze the camera, animation clock and listener state, suppressing transient hit effects. The prop control skips only appended item triangles, keeping sleeves, body and scenery. The timeline test retains feedback and the remote sampler. JPEG files show unmasked game frames. Counts use raw pixels before JPEG encoding. The checks cover visible movement and continuity, without measuring whether players can identify the gesture.

[Measurements](measurements.json) include module and server hashes, revisions, timings in microseconds and image digests. Each row records changed pixels. Reload compares ready with midpoint. Switch compares ready with knife. Crouch compares standing and crouching at midpoint. Null marks shorter inventory cases.

From the repository root, verify the saved measurements and photo hashes with the first command. To regenerate, use .NET 10, Chrome and the existing Python browser tools with both matching published directories.

```powershell
python -B game/qa/continuity_pose.py
$env:PYTHONPATH = (Resolve-Path ../browser-tools).Path
python -B game/qa/continuity_pose.py --pair .local-check/roundtrip-r2 .local-check/continuity-r3
```
