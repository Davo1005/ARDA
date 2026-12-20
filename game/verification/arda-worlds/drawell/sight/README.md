# Salt Archive · braking at the east shelf

Compare A2's view on release at [tick 312](after/released-a2-312.webp) and [tick 313](after/released-a2-313.webp). C7 is farther away and appears higher in the image. At 312, the ray towards C5's torso enters the shelf at 1.653 m. The shelf rises to 1.85 m. The shallower ray to C7 remains at least 1.943 m high while crossing it. Only C7 takes the hit. At 313 both paths clear and C5 takes the hit. The same change occurs one tick later with A2 [held at 313](after/held-a2-313.webp) and [held at 314](after/held-a2-314.webp).

The recipient comes from the [16-player room](../rooms/comparison.json). The [removal controls](../rooms/exclusions.json) confirm the two heights and who takes each shot. The figures below count visible body pixels with only the named player's weapon triangles omitted. The local player keeps the first-person weapon. The two counts in each cell give **body / equipped** in WebGL at 640 × 360.

| Policy | Tick | A2 sees C5 | A2 sees C7 | C5 sees A2 | A2 hits | C5 hits |
|---|---:|---:|---:|---:|---|---|
| Release | 310 | 116 / 127 | 186 / 190 | 30 / 30 | None | None |
| Release | 311 | 189 / 201 | 168 / 170 | 32 / 36 | C7 | None |
| Release | 312 | 286 / 298 | 144 / 149 | 152 / 156 | C7 | None |
| Release | 313 | 342 / 355 | 110 / 112 | 368 / 372 | C5 | A2 |
| Release | 314 | 431 / 444 | 97 / 102 | 524 / 528 | C5 | A2 |
| Held | 310 | 66 / 76 | 143 / 147 | 24 / 24 | C7 | None |
| Held | 311 | 133 / 142 | 142 / 147 | 24 / 24 | C7 | None |
| Held | 312 | 215 / 226 | 119 / 124 | 31 / 33 | C7 | None |
| Held | 313 | 279 / 291 | 97 / 102 | 226 / 228 | C7 | None |
| Held | 314 | 362 / 371 | 95 / 100 | 406 / 408 | C5 | A2 |

WebGL and Canvas both show at least part of each subject in all 120 target measurements per build. At 360 × 204 the smallest exposure is just four body pixels in Canvas for [C5 looking at A2](after/held-c5-310.webp). A visible edge may be hard for a player to recognize. Removing the local weapon changed none of the target-dependent RGB counts. The selected frames and measurements agree between the two builds.

## How to read the evidence

- [sight.json](sight.json) keys use `policy-seat-tick`. Each record has native occupied and duel recipients (`victim` and `duel`), native margin, pose digest, matching image digest and both WebGL and Canvas readings at 360 × 204 and 640 × 360.
- The photographs are lossless WebP exports of the actual WebGL gameplay canvas at 640 × 360, including the held weapon. The roster consists of 16 Fitters equipped with slot 19. No DOM labels, hit feedback or diagnostic highlights are composited onto them.
- Each still places every player at the recorded 60 Hz coordinates and uses the exact look angle for that observer. Other players retain route yaw and stance. The 20 Hz client tracker supplies stride phase and amount only. The clock starts at 4,500 ms. This compares discrete native samples before firing, without packet delay or accumulated local camera smoothing.
- `body` and `full` count distinct screen positions with at least one visible sample. WebGL keeps world and peer depth and reads target alpha. Canvas compares depth with and without the subject and collapses the extra centre rays to screen positions. `after` retains both verified WebGL 640 masks. Each sorted offset is 640 × y + x from the top left. Boxes use exclusive right and bottom bounds. Different samples of one pixel may show different actors. C5 and C7 share 14 equipped mask coordinates at release tick 312.
- `rgb` and `bodyRgb` count colour changes when omitting the subject from the equipped and body-only scenes. These may include shadows. `onFull` and `onBody` count changes within the corresponding geometry. A partial sample can survive geometry testing but resolve to the same colour. At released tick 310 in Canvas 360, C5 has 31 body positions and 30 changed colours within them. `unheldRgb` and `unheldOnFull` repeat the equipped comparison without the observer's local weapon. `local` counts overall pixels changed by hiding that weapon.
- The body pass removes only the named character's attached prop faces in a test page. Joint transforms and other equipment remain in place. Each normal WebGL 640 frame from this instrumented page must match the separate untouched capture pixel for pixel.

## Reproduce

Use the published Frond and Drawell builds with their matching room ledgers, Playwright, Chrome and Pillow. Run from the repository root.

```powershell
python game/qa/drawell_sight.py before --url http://127.0.0.1:5081
python game/qa/drawell_sight.py after --url http://127.0.0.1:6932
python game/qa/drawell_sight.py archive
python game/qa/drawell_sight.py verify
```

The two captures use the shared [native samples](../rooms/poses.json.gz) and each publication's identifiers from the room comparison. These match the separate release ledgers used for the original captures. Pass `--nav .local-check/drawell-rooms/sealed` to replay newly generated `before-poses.json` and `after-poses.json` instead. The archive command requires all 80 before/after RGB digests, both sets of masks, all counts, native poses and recipients to agree. The last command verifies the saved files offline.
