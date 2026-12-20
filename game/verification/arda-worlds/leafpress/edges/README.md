# Salt Archive · the two prints on shelf 20

Leafpress draws each opaque sky first, then its gold margin and the dark sheet behind both. The depth test can discard work beneath the sky. The three rectangles retain their positions, materials, winding and sizes. The artist’s remaining marks, their stacking order, the lamps and the post stay intact. The shelf still has 1,053 faces and 2,310 triangles.

## Isolated cost

[Timing](timing.json) and [raw samples](samples.json.gz) cover two Chrome launches with opposite page creation order. Four pages use Nightferry. Full is unchanged, copy passes the same script through the browser override, rims cuts the two hidden interiors into four strips apiece, and front reverses just the first three rectangles of each print. Each page sees both sides, standing at 1× and crouched at 2×, at High detail with a small yaw sweep. Rotating the page order and reversing halfway gives 64 matched six-frame blocks per variant. Times below are milliseconds for 800 × 450 WebGL frames, through completion and a one-pixel readback.

| Draw order or trial | Median | p95 | Median change per paired block | Faster blocks |
| --- | ---: | ---: | ---: | ---: |
| Nightferry | 7.6 | 9.8 | — | — |
| Identical copy | 8.0 | 10.1 | +0.400 | 23/64 |
| Cut rims | 7.1 | 9.0 | −0.600 | 42/64 |
| Front first | 6.9 | 9.0 | −0.625 | 49/64 |

Front first improved both launch orders (−0.475 and −0.800 ms). The paired change was −0.9 ms on each magnified side. At 1× the measured differences of −0.30 and −0.35 ms were smaller than the gap between the identical controls. These short local measurements capture close views with no actors. They cannot predict frame rates on another device. A useful follow-up would check front-to-back drawing of other opaque rectangular insets on an independent GPU with an identical-build control.

## What stayed visible

[Matched pictures](pictures.json) identify the lossless [Nightferry frames](../../nightferry/views/after) by filename and SHA-256. The 61 positions and settings include close views of the keeper’s hand, needle and paper, two broadside returns, both post faces and the distant reader. WebGL and Canvas both use 640 × 360. Each comparison decodes both frames to RGB. The copy, front and released code preserve all 122 images and the entire 512 × 512 packed sunlight texture. Cutting interiors saved no triangles. It added 24 and changed four WebGL pixels across the low fox and near landing views by one level, so those cuts stay in the diagnostic script only. The photographs establish agreement at the measured cameras.

[Trial](front-controls.json) and [published](release-controls.json) replay the [Nightferry room controls](../../nightferry/edges/matches.json). Both native publications yielded the same 16 pairs of pre-shot and post-shot player states. All 32 gameplay images from WebGL and Canvas matched the archived lossless hashes at 1× and 3×, including the world impact and local hit feedback. The poses include A2 aiming toward C5, C2 standing or crossing in either direction, hits and misses. In the 40 moving actor rows the visible body and equipped masks, arm and hand contribution, and boot-shadow support agree exactly. The tests preserve other players’ depth as they omit one subject’s components.

## Reproduce

Use Python with Playwright, Google Chrome, Pillow and .NET 10 from the repository root. Serve Nightferry on 5081 from `.local-check/nightferry-live` and Leafpress on 7199 from `.local-check/leafpress-live`. Override the URLs and corresponding package directories with `--old`, `--new`, `--baseline` and `--package`. Run the timing pass separately on an idle machine.

```powershell
python -B game/qa/leafpress_edges.py timing --out .local-check/leafpress-art/check
python -B game/qa/leafpress_edges.py trials --out .local-check/leafpress-art/check
python -B game/qa/leafpress_edges.py publication --out .local-check/leafpress-art/check
```

The last step verifies both source hashes, checks that the three-line reversal exactly reproduces the published script, and compares the replays. The SHA-256 of the released `nightferry.js` is `c59b12111795fd2d67732f6bd7dc890d5b2e0a8f3f907dc499dc1b10d1bfef94`. Raw pictures and room data stay in `.local-check/leafpress-art`. Graphics driver or browser changes can alter archived screenshot hashes.
