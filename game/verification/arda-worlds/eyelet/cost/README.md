# Spindle Quay · Market print timing

[Measurements](comparison.json) · [Raw WebGL timings](draws.json.gz) · [Replay driver](../../../../qa/eyelet_cost.py)

Every block uses three anonymous Chrome pages. A and B load the same Runout release in separate browser contexts. C loads Eyelet. The browser opens them in A, B, C order, then a second fresh browser opens C, B, A. The six possible draw orders occur equally often for each pose. All three pages use the same camera, times, small yaw movement, quality level and zoom for a given block.

The six Sailcloth positions each have 48 blocks of six draws per page. The boat is repeated at the end of each process, so it has 96 blocks and 576 draws per page. The balanced six-view summary uses only the first boat pass to keep the views equally weighted. Including the repeats gives 2,016 timed draws per page.

Each pose uses three environment detail levels and two zooms at 800 × 450. Four warmup draws precede each group. The measurement clears still-frame reuse, renders the complete environment without actors, then calls `gl.finish()` and reads one centre pixel. Completion includes the wait for WebGL. These are isolated local draw times. A live match can have different workloads.

## Completed frames

Each build column gives median / p95 milliseconds. Each difference is the median of the signed differences between six-frame block medians. A negative C − A means Eyelet took less time than A. B − A measures the variation between the identical builds.

| View | A, Runout | B, Runout | C, Eyelet | B − A | C − A | C − B |
|---|---:|---:|---:|---:|---:|---:|
| Six views | 4.6 / 6.4 | 4.6 / 6.5 | 4.5 / 6.3 | 0.0 | -0.15 | -0.125 |
| Boat, both passes | 5.0 / 6.9 | 5.1 / 7.1 | 4.5 / 6.3 | 0.15 | -0.4 | -0.45 |
| Landing | 4.3 / 5.9 | 4.5 / 6.2 | 4.2 / 5.8 | 0.15 | -0.15 | -0.15 |
| Market | 4.4 / 6 | 4.4 / 5.7 | 4.3 / 5.7 | -0.05 | -0.05 | 0.025 |
| Bench | 4.4 / 5.8 | 4.3 / 5.9 | 4.4 / 5.9 | 0.0 | -0.05 | -0.05 |
| Door | 4.9 / 6.9 | 4.7 / 6.7 | 4.8 / 6.9 | 0.0 | -0.05 | 0.0 |
| Quay | 5.1 / 6.6 | 5.0 / 6.6 | 4.9 / 6.5 | -0.05 | -0.05 | -0.05 |
| Boat, A loaded first | 4.7 / 6.9 | 4.7 / 6.8 | 4.2 / 5.9 | 0.15 | -0.35 | -0.45 |
| Boat, C loaded first | 5.5 / 7 | 5.4 / 7.5 | 4.9 / 6.4 | 0.05 | -0.4 | -0.45 |
| Boat, 1× | 5.2 / 7.1 | 5.2 / 7.1 | 4.6 / 6.4 | 0.125 | -0.5 | -0.5 |
| Boat, 2× | 4.8 / 6.7 | 4.9 / 7 | 4.4 / 6 | 0.15 | -0.35 | -0.4 |

## What the comparison shows

The boat is the clearest gain. Eyelet's completion median fell to **4.5 ms** against 5.0 and 5.1 ms for the identical builds. Its p95 fell to **6.3 ms** against 6.9 and 7.1 ms. For each block, compare C's median with the mean of A and B's medians. C was faster in 84 of the 96 boat blocks, tied in two and slower in ten. The median shift was −0.488 ms.

The boat still shows lower paired costs against both controls in each load order, at each of the three draw positions, at both zooms and at every detail level. The six-view improvement is smaller. At the market entrance, C beats A by 0.05 ms but trails B by 0.025 ms on paired block medians. At the door, p95 matches A and rises 0.2 ms against B. Those views provide weaker evidence of a change.

Only the sailmakers’ mesh has a different vertex and face digest. The three back layers on each print now leave a shared 834 × 630 mm opening behind the opaque face. Across the three prints this removes 4.72878 m² of overlapping material. The back layers shrink from 7.5231 to 2.79432 m², down 62.86%. The total planar area of the market artwork, including overlap, falls from 10.9218 to 6.1930 m². The complete sailmakers’ mesh grows from 555 to 609 triangles. Area is measured in the print plane. Actual shading work also depends on camera angle, clipping and depth tests.

The 44.73-second run used Chrome 159.0.8154.107 on Direct3D 11 with WebGL multi-draw available. Timing differences, especially away from the close print view, can vary on other machines. The archived data separates CPU submission, forced completion and a second idle readback. The p95 values use the nearest rank.

## Repeat

Run this check from the repository root with Python 3.10 or later to recompute the summaries offline.

```powershell
python -B game/qa/eyelet_cost.py --verify
```

For fresh measurements use Playwright for Python, Pillow, Chrome and separate running releases. This example assumes Runout on 5081 and Eyelet on 7241. Substitute the local ports used by each release. The optional `--pilot` flag limits the run to the boat with one pass per process.

```powershell
$q = 'game/qa/eyelet_cost.py'
$out = '.local-check/eyelet-cost/repeat'
python -B $q http://127.0.0.1:5081 http://127.0.0.1:7241 --out $out
python -B $q --verify --out $out
```
