# Bluewake · Cerulean Lift

[Compare the street photos](index.html) · [Step through both approaches](index.html#motion) · [Play locally](http://127.0.0.1:5081/?world=lisbon)

At the foot of the stairs the porters have added a low blue enamel strip to the south side of the clinic lamp. It makes 46 more blocked lines visible. The ironwork stays clear of the glowing signal. Stand between the stairs and the clinic, then look back from the water to see the two lower strips separate.

## How much enamel

The server already stops shots on the 44 cm post. Its open cage made the gap look shootable. The [new tie](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/lisbon/fanlight.js) adds six faces to the existing decorative mesh, 568 → 580 triangles. The two earlier ties, collision volume, player motion, bots and damage rules are untouched.

We tested six heights on the same two paths. The 408 mm span, 6 mm depth and 1.212 m centre height stay fixed. The last two columns count **positions with no strong pixel change** at 360 × 204. Each path has 61 positions. WebGL had none missing at any tested height.

| Height | Newly marked | Minimum margin on the packed strip | South Canvas missing | North Canvas missing |
|---:|---:|---:|---:|---:|
| 5 mm | 44 | 0.500 mm | 19 | 4 |
| 6 mm | 44 | 1.000 mm | 13 | 3 |
| 8 mm | 44 | 2.000 mm | 6 | 1 |
| 10 mm | 46 | 0.066 mm | 3 | 0 |
| **12 mm** | **46** | **1.066 mm** | **0** | **0** |
| 14 mm | 46 | 2.066 mm | 0 | 0 |

The [room geometry](routes/gauges.json) accounts for crossings in both directions. The [motion trials](motion/trial.json) replace only the lamp module in a private copy of the earlier game. A strong pixel changes by more than 16 in any 8-bit RGB channel versus the original at that position. The two published packages reproduced every count for 12 mm. Across 244 matched pairs, the minimum was 16 and 5 on south and north Canvas and 29 and 15 on WebGL. The [motion viewer](index.html#motion) displays a fixed 160 × 96 crop of each 360 × 204 frame. The crop includes every changed pixel. The camera is supported on the ground throughout. Sample spacing is constant and playback is slowed for inspection.

## What players can still see and hit

- [Room tests and routes](routes/README.md) found 1,174 of 2,376 blocked segments intersect the visible shaft or frame, up from 1,128. **1,202 are still unmarked.** All 94,668 clear segments avoid the frame and all 3,616 successful shots still reach their recipients. The 72 nearby hits are included in that total.
- [Target visibility](lamp/README.md) retained all 576 readings for nearby hits. In 96 readings the equipped character occupied fewer pixels. The largest relative reduction went from 180 to 174 in Canvas. The 46 blocked crossings also kept the rival in view. Pixel counts cannot establish how quickly a person recognizes a target.
- [The 44 street and detail photographs](views/comparison.json) cover both renderers in both builds. The base arrows, upper fan, half-lit and full moon signals match pixel for pixel. The five ground views are ordinary street positions. The six magnified details use inspection cameras.
- [Regression results](checks/regression.json) cover 24 maps, 2,368 visits, 384 pursuits, 3,072 opening races and 2,211,840 moving sight checks. Cerulean Lift had no contacts in its 144 visits or 16 pursuits. The wider suite retains 27 visit contacts and six pursuit contacts. Both teams, 22 guided walks, both local stories and the stair trials passed. Ambient sound and footsteps default to off. The player's saved choices still apply.

## Frame timing

[The WebGL replay](timing.json) interleaved three pages showing five ground positions at two zooms and three detail levels, including a second copy of Keelturn. Each page rendered 2,160 measured frames at 800 × 450. We rotated the draw order and reversed the page order for the second pass.

| Page | Median completion | 95th percentile | Median paired block change |
|---|---:|---:|---:|
| Keelturn | 15.6 ms | 31.6 ms | reference |
| Keelturn repeat | 15.7 ms | 31.4 ms | +0.175 ms |
| Bluewake | 15.9 ms | 31.9 ms | +0.050 ms |

Each paired change compares the medians of two six-frame blocks. The largest positive change on a single approach was +0.375 ms on the return, where the unchanged game measured +0.400 ms. The measured difference is comparable to variation between identical builds. These timings include forced completion and a pixel readback on one computer. They do not predict frame rates on other devices.

## Release and replay

[Previous build](../keelturn/README.md) · [Portable launch](portable.json) · [Atlas](atlas.json) · [Player walks](live.json) · [Release manifest](release.json)

Compare the Keelturn build at `fc338e025b72` with Bluewake. Only Cerulean Lift changed revision, from `87f583dd0f2c` to `fc4c832a2479`. All 144 atlas pictures are unchanged. A clean run from 1,318 indexed game and startup files served all 24 worlds. Both local ports matched 1,144 HTTP assets each and completed the Bakery walk with touch and keyboard between them.

For a quick check use `python game/qa/bluewake_smoke.py` from the repository root. Add `--url http://127.0.0.1:5081` to check a running Bluewake build as well. This only needs Python 3.10 or later. Open [index.html](index.html) from the local checkout for the interactive comparison.

For a new capture use separate loopback publications with independent scratch accounts. The example expects Keelturn on 5081, Bluewake on 7240, Chrome, Python 3.10+, Pillow and Playwright. The trial file is input to the motion check. Run the timing pass with other replays stopped.

```powershell
$left = 'http://127.0.0.1:5081'
$right = 'http://127.0.0.1:7240'
$out = '.local-check/bluewake-review'
New-Item -ItemType Directory -Force "$out/motion" | Out-Null
python -B game/qa/bluewake_views.py $left $right "$out/views"
python -B game/qa/bluewake_trial.py $left "$out/motion/trial.json"
python -B game/qa/bluewake_motion.py $left $right "$out/motion"
python -B game/qa/bluewake_cost.py $left $right "$out/timing.json"
```

The [route replay](routes/README.md#repeat), [actor masks](lamp/README.md#repeat) and [all-world checks](checks/README.md) include separate reproduction instructions. Keep the possible vertical member in private testing until it has equivalent coverage.
