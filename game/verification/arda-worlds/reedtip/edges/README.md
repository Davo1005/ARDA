# Reedtip · the kitchen tangent

At heading 107 the original kitchen hid a crouched courier from a standing observer (SC) and a crouched observer (CC). Both shots still counted. The two stances have different causes. See [standing before](before/lane-hidden-webgl.webp) and [after](after/lane-hidden-webgl.webp), then [crouched before](before/low-0-canvas.webp) and [after](after/low-0-canvas.webp).

## Why the shot counts

The shooter starts at (48.75, −5.05) and the rival at (53.075, −5.05). At X 52.01 the server ray clears the end of the south wall by 1.034 mm, then enters the 450 mm target cylinder with 0.010 mm of radial margin. The server heights at the wall are 0.9604 m in SC and 0.8700 m in CC. Neither line intersects the actual body mesh. The nearest posed torso vertex still projects 5.949 mm **inside** the original wall end.

At a standing eye height of 1.33 m, 137 used Wayfinder vertices project above the 1.28 m cedar. The highest reaches 1.3553 m, below the tile top at 1.38 m. At a crouched eye height of 0.95 m, even the highest projected vertex reaches only 1.2651 m. The tile alone explains SC. The cedar alone can hide the entire rival in CC.

### Removing layers in the original scene

Each cell gives WebGL pixels and Canvas depth samples at 480 × 270. All changes in this table are temporary browser controls with unchanged server geometry. [Isolation data](isolation.json) includes Wayfinder, Fitter, Signal, the tick 16 sidestep, an unrelated positive control in the umbrella yard, and a restoration pass.

| Omission or trial | SC | CC |
|---|---:|---:|
| Original | 0 / 0 | 0 / 0 |
| Remove only the six cap faces | 141 / 242 | 0 / 0 |
| Trim cap width and length to the cedar footprint | 0 / 0 | 0 / 0 |
| Also lower the cap by 10 cm | 141 / 242 | 0 / 0 |
| Remove the cedar slab only | 823 / 886 | 884 / 1,064 |
| Remove the entire south wall assembly | 988 / 1,141 | 930 / 1,104 |
| Remove counter, north wall or slats separately | 0 / 0 | 0 / 0 |

## Movement and limits

Reedtip slopes the cedar end and tile inward while keeping the original stone foot and four 22 mm brass straps. The camera can catch the courier through the narrow spaces between the straps.

All 430 recorded shots that damage a target have a visible body in both renderers after the change. The original had 14 invisible hits in WebGL and 15 in Canvas. At the initial tangent SC gains 25 WebGL pixels and 22 Canvas samples. CC gains 31 and 70. In both stances the newly visible sliver is the body, with no hand or device at that sample. The ray still clears the skinned shape. Visibility of the target and intersection of its body mesh are separate tests.

Across the 656 replay positions, 142 WebGL and 140 Canvas body masks change. Neither path loses a previously visible body. These totals include glimpses **before** an accepted shot. In the CC approach with direction +1 the body reappears at tick 39, while damage resumes at 41. Heading 103 and its photos stay unchanged.

The [paired report](comparison.json) records inclusive tick intervals for heading 107 in the kitchen and 103 at the umbrella yard, both movement directions, turning on tick 16. A mask counts occupied actor samples. The body includes hands but excludes the handheld device. Hand-only and equipment-only controls render those parts separately and their counts are not additive. WebGL counts distinct coordinates with nonzero alpha. Canvas includes the extra depth samples in the aiming area. Both tests keep the original floor and other world geometry.

The 16 matched photo pairs use the first-person view at 640 × 360 with the local weapon. Photo RGB counts include the rival’s complete appearance. The inherited labels `hidden`, `first` and `open` refer to fixed samples at ticks 0, 6 and 12 in the kitchen, and 0, 7 and 12 at the yard. For precise visibility onset use the report’s tracks. The `low` shots use CC at 0 and 3. At tick 0 the revised SC photos change 34 WebGL and 25 Canvas RGB pixels when the target is removed. CC changes 53 and 49. RGB support on the edge establishes that pixels change, not that a person can identify the courier.

## Repeat

Serve Fanlight and Reedtip locally. Run from the project root with Chrome, Python, Playwright and Pillow.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/reedtip_edges.py before --url http://127.0.0.1:5081
python -B game/qa/reedtip_edges.py after --url http://127.0.0.1:7202
python -B game/qa/reedtip_edges.py seal
```

The test replays [Pinwing’s original room poses and hit ledger](../../pinwing/motion/room.json.gz) at each served map revision. It does not fire fresh server shots. The baseline body, hand and gear hashes match the [earlier masks](../../pinwing/motion/after-masks.json.gz) exactly. [Reedtip masks](after-masks.json.gz) retain both renderers’ counts and hashes per pose.
