# Salt Archive · longer replay comparison

[Explore the frames offline](index.html) · [Earlier three-round result](../../drawell/timing/README.md) · [Back to Homewake](../README.md)

At a matched game timestamp, the typical cost matters for a player following the same route. An occasional stall also matters. This comparison reports both. The first two timing columns take the median of six repetitions at each position, then the percentile over 94 positions. The pooled column keeps every timed frame, including the slowest runs. All values are milliseconds. Each cell follows the build order at left.

| Build pair | Matched p50 | Matched p95 | Pooled p95 | Static GPU p95 | Raw samples |
|---|---:|---:|---:|---:|---|
| [Frond / Drawell](forward.json) | 1.05 / 1.20 | 2.32 / 2.42 | 4.30 / 3.40 | 1.76 / 2.05 | [Frames](forward.json.gz) |
| [Frond / Frond](frond.json) | 0.90 / 0.90 | 1.49 / 1.49 | 2.18 / 2.93 | 2.05 / 1.73 | [Frames](frond.json.gz) |
| [Drawell / Frond](reverse.json) | 1.10 / 1.05 | 2.09 / 1.98 | 3.58 / 4.00 | 2.05 / 1.91 | [Frames](reverse.json.gz) |
| [Drawell / Drawell](drawell.json) | 1.10 / 1.25 | 2.07 / 2.64 | 3.40 / 4.07 | 1.91 / 2.05 | [Frames](drawell.json.gz) |

## Reading the results

Drawell’s matched p95 was 0.10 ms higher in the first order and 0.11 ms higher when the builds traded places. The earlier gaps were 0.34 and 0.15 ms. For the same 94 timestamps, the median paired change from Frond to Drawell was +0.05 ms in the first order and zero in the other. Pooled p95 went the opposite way in both orders. Frond compared with itself differed by 0.75 ms at pooled p95 and by 0.32 ms at static GPU p95. Drawell compared with itself differed by 0.57 ms at matched p95. The two cross-build gaps are smaller than this control. These runs do not establish that the orchard changes the cost of a match.

**Frames 58, 78 and 83** give the three highest median draw times in all eight series, including both duplicate comparisons. Across the eight series they range from 7.15 to 10.30 ms, 6.00 to 9.05 ms and 7.85 to 9.35 ms respectively. Use these timestamps and their adjacent frames for a separate diagnostic pass.

All four comparisons used one 16-seat tape. All 106 actor sets agree. The 16 checkpoints show zero change in the world image, static image and actor masks. The initial 12 frames warm the renderer. The remaining 94 × 6 × 2 × 4 give 4,512 timed draws. A control renderer measures the same static cameras before and between 12-frame blocks. The order alternates across blocks and rounds. Static GPU time comes from a separate instrumented pass.

Desktop Chrome used Intel UHD Graphics 770, High, 800 × 450. These measurements cover the recorded match only. The [optional orchard](../../drawell/film/cost.json) and [harbour return](../film/cost.json) have separate measurements. Frame numbers on the chart count from zero. The lines join recorded samples. Values in between were not measured.

## Reproduce

The first command checks the archived data offline using Python 3.10 or later. It rebuilds timing summaries from the compressed frames and checks the local chart data against the same samples. For a new session, publish Frond (`c9e40b1b`) and Drawell (`7401c404`) in different directories with the .NET 10 SDK. Use [the browser prerequisites](../../../../../context/TECHNICAL.md#glint-checks) and keep other graphics work idle.

```powershell
python -B -X utf8 game/qa/homewake_tail.py game/verification/arda-worlds/homewake/timing
$work = '.local-check/salt-tail'
./game/qa/homewake_tail.ps1 -Frond .local-check/frond-brass -Drawell .local-check/drawell-well -Work $work
python -B -X utf8 game/qa/homewake_tail.py "$work/review" --pack $work
Copy-Item game/verification/arda-worlds/homewake/timing/index.html "$work/review/index.html"
```
