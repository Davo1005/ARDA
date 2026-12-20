# Cerulean Lift · Cost of the northern return strip

[Timing summary](comparison.json) · [All blocks and mesh vertices](draws.json.gz) · [Moving views](motion.json.gz) · [Original approach](../../northreed/return/README.md)

**Keep the 8 mm enamel strip.** Across 216 matched WebGL blocks the median estimated cost was 0.000 ms. The version without the strip finished sooner in 106 blocks, later in 106 and tied in four. Each camera's estimate changed sign when the loading order reversed. Variation between identical copies was larger than any camera's overall estimate. The [earlier timing difference](../../northreed/README.md) cannot be reliably attributed to the 12 triangles on this evidence.

The strip registered in all 61 original return views on both renderers. All 122 sets of pixel measurements matched the earlier reference. In the weakest Canvas view the strip still contributes only five strong pixels. Visibility on a physical handset remains untested.

## Three isolated copies of Fallboard

A and B load the published Fallboard lamp. C requests the same module and omits only the lower northern strip in the browser response. The served game stays intact. The measured mesh goes from 592 to 580 triangles. Six blue quads disappear at X 6.55, Y 1.21 and Z −19.89. Every other face retains the same ordered vertices and material. The other 43 mesh hashes match. All three pages report map revision `6f6ac17af8ab`. Only the in-memory C response differs.

The timings below are milliseconds to complete a WebGL frame at 800 × 450 on Chrome 159.0.8154.107 using Direct3D11. Each pair of values under A, B and C gives median and p95. For each block the strip estimate is the average of the A and B medians minus the C median. A positive estimate means C completed sooner. The control gap is the absolute difference between A and B block medians. The last three columns give the medians of the block measurements.

| Camera | A | B | C | Strip | Control gap | Strip in ABC / CBA load order |
|---|---|---|---|---:|---:|---|
| Combined | 6.7 / 12.2 | 6.6 / 11.6 | 6.7 / 12.2 | +0.0000 | 0.7500 | +0.0000 / +0.0000 |
| return | 6.1 / 11.7 | 6.2 / 11.2 | 6.2 / 12.6 | +0.1125 | 0.8500 | +0.2125 / -0.0375 |
| northbound | 6.8 / 12.7 | 7.0 / 12.1 | 7.0 / 12.3 | +0.0500 | 0.6250 | +0.1250 / -0.0125 |
| westbound | 7.0 / 12.3 | 6.6 / 11.3 | 6.8 / 11.7 | -0.0750 | 0.7500 | -0.1750 / +0.1625 |

Each load order uses a fresh Chrome process. Each arm has a separate browser context. The first process visits the return, northbound and westbound cameras in that order. The second reverses both camera order and page loading order. Each camera uses three detail levels and two zooms. The second zoom also crouches the player, as in the original test. After four warm-ups per setting, each of the six possible arm orders runs once, with six frames per arm per block. The full run includes 216 blocks and 3,888 measured draws. Frame completion includes `gl.finish()` and single-pixel readback. The measurements concern this machine and this draw workload.

## Visibility on the approach

The 61 original camera positions run separately on WebGL and Canvas at 360 × 204. A and B match byte for byte at each pose. A strong pixel differs by more than 16 levels in any RGB channel between A and C. The links compare lossless frames with the strip present and absent.

| Renderer | Strong pixels min / median / max | Strong counts matching Northreed | Frame 6 | Frame 30 |
|---|---|---:|---|---|
| WebGL | 18 / 48 / 246 | 61 of 61 | [A](webgl-6-A.webp) / [C](webgl-6-C.webp) | [A](webgl-30-A.webp) / [C](webgl-30-C.webp) |
| Canvas | 5 / 37 / 207 | 61 of 61 | [A](canvas-6-A.webp) / [C](canvas-6-C.webp) | [A](canvas-30-A.webp) / [C](canvas-30-C.webp) |

## Crossing the lamp

The [Northreed reference](../../northreed/routes/README.md) identifies 82 newly marked segments across both mark assignments. The approach through the lamp now also includes south-side additions. Using the [recorded paths](../../wickglass/native/after-cerulean-tracks.json.gz), the test checks all 2,376 segments crossing the lamp block against the northern strip with original and Float32 vertices in both directions. All 166 intersecting segments still agree with [the saved entry points](../../northreed/routes/precision.json.gz). The minimum edge margin for the 82 historical additions is 4 mm in source geometry and 3.999987 mm in Float32.

Of those 82, 76 intersect the current frame only because of this strip. The six others also cross the newer south rail. They occur on C6/A8 at steps 398, 403 and 433 in each mark assignment. This test compares visual geometry against archived movement. It does not repeat room attacks or change collision.

## Reproduce

Use Python, Pillow, Playwright and Chrome from the project root. Serve Fallboard on 7243, or provide another local origin with `--url`. Run the timed command without other heavy workloads. The final command works offline with Python and Pillow and checks the saved timings, geometry, approach readings and photographs.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/fallboard_lamp.py'
python -B $script capture
python -B $script verify
```
