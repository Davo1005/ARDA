# Coil Market · Reading the wax in a moving view

[Interactive comparison](../index.html) · [Measurements](comparison.json) · [Lossless crops](tiles.json.gz) · [Test driver](../../../../qa/sealcut_cut.py)

The two winged wall seals still point toward the courier's letter. The courier now carries a matching dark V pressed into flattened gold wax. A bronze lip leaves the folded flap visible. The stamp uses two joined shapes with broad ends. The cut extends farther down the centre and its arms separate above the tip.

| Standing at the gate, 1× | Looking directly at the wall, 1× |
|---|---|
| ![Reedwax from the gate](before-gate-0-0.webp) | ![Reedwax at the wall](before-walk-0-518.webp) |
| ![Sealcut from the gate](after-gate-0-0.webp) | ![Sealcut at the wall](after-walk-0-518.webp) |

## How much of the V survives?

At 360 × 204, render the unmodified scene first. In three test tabs omit both arms, the left arm or the right arm from the letter. Keep the rest of the painting, including the two large seals. Count a pixel if a colour channel changes by at least 32 levels. Each arm needs at least one independent pixel. For a distinct V, an interior column must start and end lower on the screen than columns on both sides. These measurements describe the rendered shape. They do not measure human recognition or the speed of a mobile GPU.

| Test | Reedwax | Earlier private oval | Sealcut |
|---|---:|---:|---:|
| Gate, 17 bearings | 0 | 12 | 17 |
| Gate, 17 bearings with smoothing | 0 | 9 | 17 |
| Approach, 45 positions | 24 | — | 45 |
| Approach with smoothing, 45 positions | 22 | — | 44 |

The [private oval](../../reedwax/wax/README.md) used the same outer dimensions. Its eight smoothed misses were offsets −8, −7, −6, −5, −3, +6, +7 and +8. Each unit is a sixteenth of a projected centre pixel. All eight pass on the published shape. At the central bearing, the old V contributed two strong pixels in one column. The new cut covers eleven across three columns. With smoothing the counts are zero and twelve.

## Moving from the gate

Use positions 474–518 from the [Goldfold walk](../../goldfold/routes/README.md), including both ends of the 4.325 m passage. Hold the measured standing height and turn the camera toward the centre of the repair wall. This gives the first walking sample a different heading from the fixed gate camera. At the wall the new V occupies 33 columns in both settings.

Each arm contributes independent pixels at every sampled position. On [step 475 with smoothing](after-walk-1-475.webp) the tip flattens despite eleven strong pixels. Compare [that step without smoothing](after-walk-0-475.webp) and [the next position](after-walk-1-476.webp). Use the viewer's **Քայլ 475** button to jump there and enlarge the actual drawn pixels. [Nearby angles](../tip/README.md) test sensitivity to a small turn.

The [96 wider comparisons](../views/comparison.json) include both directions, heights, zooms and two unaffected views near the food counter. All 32 counter and lantern captures match. Standing at the wall at 2× cuts off the bottom of the painting in both releases. Use [1×](../views/after-webgl-shelter-s-1.webp) or the [crouched 2× view](../views/after-webgl-shelter-c-2.webp) to see the entire letter.
