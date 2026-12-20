# Parallax • the gold trail on screen 7

[Comparison](comparison.json) · [Foilmark room](before-native.json.gz) · [Goldtrace room](after-native.json.gz)

Both ends of the 0.75 × 3.585 × 1.85 m screen kept the same cover. **192 shots reached their intended opponent and 200 stopped at block 7** in each publication. All 3,696 paired actor masks retained their coverage and counts of pixels distinguishable from the scene without the actor.

## Occupied shots

C1 and A2 walk to each position using the published movement code. Fourteen players stay at their initial seats. At each pair of positions C1 and A2 fire in both directions with all four combinations of standing and crouching. The bot sight check, pulse trace to the target cylinder and actual room damage agreed throughout.

| Edge | Hits | Blocked | Closest blocked line inside | Closest open line outside |
|---|---:|---:|---:|---:|
| South at Z −3.6675 | 48 | 48 | 5.575–5.595 mm | 2.373–2.394 mm |
| North at Z −0.0825 | 48 | 48 | 2.305–2.310 mm | 5.701–5.706 mm |
| West at X −2.5 | 48 | 48 | 5.058–5.167 mm | 2.733–2.850 mm |
| East at X −1.75 | 48 | 48 | 2.463–2.595 mm | 5.327–5.452 mm |
| Across the centre near Z −2.05 | 0 | 8 | — | — |

The requested offsets were 4, 10, 50, 110, 200 and 300 mm on both sides of an edge. Endpoints allow 2 mm of walking tolerance. The table gives the measured clearances at the two corners of each face.

## Movement and sight

[Foilmark](before-paths.json.gz) and [Goldtrace](after-paths.json.gz) reproduce [Sunletter's recorded runs](../../sunletter/after-parallax.json). Both publications match 21,687 positions on 32 tracks, 128 assignments, 128 door returns, four circuits and two 31-leg patrols. C7 and A4 have their first reciprocal clear line on tick 592 with Cyan assigned to A and 594 with Cyan assigned to B. In the latter case holding Amber at its first deck entry delays the opening until tick 597.

Each renderer checks 616 views with the carried item and again with its mesh hidden. The vest, slot and hand pivots remain present. The 392 shot views use the occupied room. The other 224 isolate the moving target.

- The C7/A4 replay provides 192 views over ticks 589–600 in both directions. The sequence compares 20 Hz client presentation and native positions with the camera aimed along the native torso ray. The moving runs also include travel headings.
- C5 passes closest to the south end on its B route at tick 399. A2 observes from two positions, crouched west and standing east. Each observation follows the native positions across ticks 393–408 with the client gait. All 32 views retain a visible rival.

| Renderer | Minimum clear shot pixels with / without item | Minimum C5 pixels with / without item | C7 at 594 aimed / travelling / aimed at parked A4, equipped |
|---|---:|---:|---:|
| WebGL 800 × 450 | 1,314 / 1,314 | 5,876 / 5,852 | 10,538 / 0 / 80 |
| WebGL 360 × 204 | 288 / 288 | 1,249 / 1,246 | 2,235 / 0 / 21 |
| Canvas 640 × 360 | 785 / 785 | 3,704 / 3,694 | 6,655 / 0 / 42 |

In each equipment pass, 116 of the 200 blocked lines still show some target pixels on narrow WebGL. The other two modes show fragments in 118. Visible geometry alone cannot establish a clear shot or human recognition. In 91 WebGL readings past an endcap, the colour difference against the background changed. The summed differences over each actor mask varied from −0.0432% to +0.0294%. All Canvas readings match.

## Reproduce

Run `python -B game/qa/goldtrace_routes.py verify` from the repository root with Pillow and Playwright available. This reconstructs the paired readings and checks both digests. The candidate files contain only replacement readings keyed to the corresponding baseline. The movement verifier rehashes the shared Sunletter positions, opening windows, full contact traces and patrols.

[Equipped baseline](before-masks.json.gz) · [Equipped changes](after-masks.json.gz) · [Body baseline](before-bare.json.gz) · [Body changes](after-bare.json.gz)

For a fresh test with Chrome and .NET 10, run the [driver](../../../../qa/goldtrace_routes.py) with `before`, `after` and `compare` in order. Defaults pair Foilmark on 5081 and Goldtrace on 7251 with their respective publications in `.local-check`. Override with `--publication` and `--url`. The [room driver](../../../../qa/goldtrace_routes.cs) and [movement replay](../../../../qa/ParallaxArrivals/run.py) load each publication directly. The measurements cover Chrome on this machine. Physical phones remain untested.
