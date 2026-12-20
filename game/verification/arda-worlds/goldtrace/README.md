# Goldtrace · Parallax

[Open the Armenian viewer](index.html) · [Explore Parallax](http://127.0.0.1:5081/?world=observatory) · [Publication](release.json)

[![Three small mirrors and gold triangles at the end of the rack](views/webgl-after-lane2.webp)](index.html)

**Explore world → Send a letter → Follow trail**. The hill crew use three salvaged mirrors to send a message between machine sweeps. The gold triangles on the snow lead to the rack. The 2× view can crop out the entire ground trail. The crew now mark each end of the rack with three gold triangles above three identical mirrors. The wax on the actual letter still answers the next question.

In the viewer drag the divider, inspect the two ends and open the full [player screens](tour/README.md). Expand the strip below the pictures to follow the end marker and the wax at 61 positions. The [viewer check](viewer.json) exercised 62 comparisons, 124 pictures and 366 position readings at each of four browser widths.

## What shipped

- The [Sunletter fitting](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/observatory/sunletter.js) fixes overlapping steel and rubber at both ends of block 7. Compare the [former stripes](views/webgl-before-wax1.webp) with the [new insert](views/webgl-after-wax1.webp). Both ends use the same bevel. All seven snow markers remain. Neither end projects beyond the old post.
- [Only Parallax changed](checks/README.md) among the 24 map revisions. The other 23 scenes still match across 791 meshes, 935 placements and 653,268 faces. The [current front and machine photos](plates.json) were refreshed from repeatable player frames. Raw changes are small at this distance, affecting three pixels in Survey array and 68 in Blind interval. The other 142 [atlas images](atlas.json) matched.
- [Both teams](checks/regression.json) reached all six covers, both ramps and the bypass. All 48 Parallax visits and 16 pursuits finished without wall contact. The [paired shots](routes/README.md) reached 192 intended opponents and stopped at the rack 200 times in each release. All 3,696 target masks matched. The 21,687 movement samples preserved the opening at step 594 with both players moving and 597 with Amber waiting.
- All 24 maps passed 2,368 fixed visits, 384 pursuits, 3,072 opening races and 2,211,840 moving sight checks. The 22 guided walks and audio preferences matched. Ambience and footsteps start muted. [Both local runs](live.json) repeated all 56 actions including both mirror choices, every dial position, reduced motion, zoom and returning to the original camera.

## Rendering on this PC

[Timing report](timing.json) · [Raw blocks](timing.json.gz) · [Measured views](views/README.md)

| Surface | Median finish, before → after | 95th percentile | Paired change | Unchanged copy |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 3.1 → 3.1 ms | 5.3 → 5.2 ms | 0.0 ms | 0.0 ms |
| WebGL 360 × 204 | 1.4 → 1.4 ms | 2.2 → 2.3 ms | 0.0 ms | 0.0 ms |
| Canvas 640 × 360 | 17.0 → 17.1 ms | 20.5 → 20.5 ms | 0.0 ms | 0.0 ms |

Each edition and control page contributed 864 frames per surface across the lane, crates and north approach. The test alternates six drawing orders, two page creation orders, two zooms and two detail settings. Finish includes a synchronous pixel read. The last columns are median paired block changes. Touch input was emulated in Chrome. Physical handset and network performance remain unmeasured.

## Private work

[Breakwater's delivery controls](tug/README.md) update when the tug receives water. All four matched views of the tug itself stayed unchanged. In the [browser study](water/README.md), a drop and two waves appear on the free wheelhouse pane only after delivery. Twelve comparisons cover both renderers. All six postcards and resets passed. This study still needs a release check in active play.

[Salt Archive](salt/README.md) retains its existing movement. Extending the lookahead to 150 ms avoids the earlier misses within that window. At a 2,500 ms departure two of five tested update patterns still bring the bots closer later. Withholding the same proposals avoids those two cases at the cost of five earlier arrivals per planning order.

## Starting elsewhere

Follow [the current handoff](../../../../context/START-HERE.md) with Git, Python 3 and the .NET 10 SDK. Start the player and run the second command in a separate terminal. The smoke check uses only the standard library. Without a URL it checks the saved evidence and local files.

```powershell
python tools/run_local.py --port 5081
python -B game/qa/goldtrace_smoke.py --url http://127.0.0.1:5081
```

The [clean startup](portable.json) used 1,319 files from the Git index. Both live ports matched 1,145 web assets each. The deeper checks use Python 3.10+, Pillow, Playwright and Chrome. For fresh native comparisons publish both [Foilmark](../foilmark/README.md) and Goldtrace to separate directories. The [Spindle Quay replay](controls.json) takes `--release game/verification/arda-worlds/goldtrace` with [foilmark_controls.py](../../../qa/foilmark_controls.py) to bind the assembly checks to this release pair.

```powershell
python -B game/qa/goldtrace_views.py verify
python -B game/qa/goldtrace_sweep.py
python -B game/qa/goldtrace_tour.py
python -B game/qa/goldtrace_cost.py verify
python -B game/qa/goldtrace_routes.py verify
python -B game/qa/goldtrace_salt.py verify
python -B game/qa/goldtrace_water.py verify
python -B game/qa/goldtrace_viewer.py
```
