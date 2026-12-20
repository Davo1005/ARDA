# Order checks for the desktop renderer

Each pair uses the same recorded match, High detail, three rounds, 12-frame blocks and a separate reference load. For each timestamp take the median over the three rounds. The first two columns of timings summarize those medians. The final column uses independent GPU queries for the static scene. All entries are milliseconds in left / right order. These samples include scheduling variation on the test computer.

## Cloudbell Conservatory

| Packages | Frame p50 | Frame p95 | Static GPU p95 |
|---|---:|---:|---:|
| [Haulback / Frond](../../frond/checks/replay.json) | 0.75 / 0.70 | 1.75 / 1.60 | 2.23 / 2.64 |
| [Frond / Haulback](cloudbell-reverse.json) | 0.80 / 0.80 | 2.61 / 2.40 | 2.67 / 2.68 |
| [Frond / Frond](cloudbell-identical.json) | 1.10 / 1.00 | 3.35 / 2.50 | 2.35 / 2.48 |

The first comparison showed an increase of 0.41 ms in static GPU p95. Reversing the builds left a difference of 0.01 ms, with Frond lower. Even two copies of Frond differed by 0.13 ms for that metric and 0.85 ms in frame p95. This run did not reproduce a consistent penalty for the inlay. Keep the [earlier geometry and visibility findings](../../frond/masks/README.md) as the reason for the current shape.

## Salt Archive

| Packages | Frame p50 | Frame p95 | Static GPU p95 |
|---|---:|---:|---:|
| [Frond / Drawell](../checks/replay.json) | 0.90 / 0.90 | 1.57 / 1.91 | 1.57 / 1.90 |
| [Drawell / Frond](salt-reverse.json) | 1.00 / 1.05 | 2.15 / 2.00 | 1.96 / 1.92 |
| [Drawell / Drawell](salt-identical.json) | 1.00 / 0.90 | 2.30 / 2.00 | 1.91 / 1.97 |

Drawell had a higher frame p95 in both comparisons. The gap was 0.34 ms on the first pass and 0.15 ms on the reversed pass. The static GPU difference narrowed from 0.33 to 0.04 ms. The median paired change at matched timestamps was zero in both directions. These recordings leave the cause of the tail difference open. Retest longer sessions before changing gameplay or rendering.

## Coverage and reproduction

Cloudbell uses 130 timed frames and Salt uses 94. Each comparison also checked all actor IDs, 16 visibility checkpoints and the same layout and recording signatures. The two copies of each build produced identical sampled static and world pixels. All three Salt comparisons preserved the sampled images. The [orchard](../film/cost.json) is a separate interactive Explore scene. It is absent from the match recording.

Use three isolated Release packages. Haulback comes from `726afc13`, Frond from `c9e40b1b` and Drawell from this release. First run the original [Cloudbell](../../frond/checks/README.md) and [Salt](../checks/README.md) checks. Close other rendering sessions. The [order runner](../../../../qa/drawell_order.ps1) repeats each comparison in reverse and then uses the newer package for both renderers.

```powershell
$frond = '.local-check/frond-brass'
./game/qa/drawell_order.ps1 -World cloudbell-conservatory -Prior .local-check/haulback-landing -Current $frond -Work .local-check/drawell-cloudbell
./game/qa/drawell_order.ps1 -World salt-archive -Prior $frond -Current .local-check/drawell-well -Work .local-check/drawell-salt
```
