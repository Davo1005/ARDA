# Spokeguard · the bike rack and tool case

[Open the offline comparison](index.html). Drag through the [stand](views/after/rear-s-1x.webp) or [bench](views/after/side-s-1x.webp). The plan follows the camera and plots the original 42 blocked shots that passed through visible gaps. Several shots share the same X and Z at different heights. To walk the route, open [Frostwheel](http://127.0.0.1:5081/?world=montreal), choose **Skip trailer → Explore world → Bicycle walk**, and turn around beside the red bicycle at the third stop.

The repair stand now has a brass wire rack and a gear on the oil guard. The same gear closes the tool case at the end of the bench. The two decorations fit inside the original collision boxes. The map keeps the original shot and movement rules. The [doorway and yard](../goldspoke/index.html) still lead to the glass studio.

## What the tests established

| Test | Result |
| --- | --- |
| [Centre aim](checks/README.md) | In the same 200 shots, all 128 direct hits remained open and all 72 blocked shots now met visible geometry. The earlier build showed geometry on 30 of those 72 lines. |
| [Visibility](checks/README.md) | The new pieces cover some shoulder pixels at the edges. Every previously visible actor in the local sample remained visible. These checks cover the measured rays and poses. |
| [Aisle](routes/README.md) | The 96 controls checked 4,033 steps. The usable strip for the player’s centre is 1.51 m. At 1 mm past either edge the player stopped at the original obstacle. |
| [Keyboard and touch](live.json) | Both runs completed the four guide stops and restored progress. A separate return trip through the studio measured 54.50 m with keyboard and 55.79 m with emulated touch. No physical phone was tested. |
| [Photos](views/README.md) | 40 WebGL and 20 Canvas pairs. [Both gallery widths](viewer.json) decoded all 120 files and matched their hashes. |
| [Release](release.json) | Two browser source files changed against Goldspoke `1f7cee1e`. Only the Frostwheel map revision changed. The [three freshly rendered atlas views](atlas.json) match the existing files. |

The [off-centre sweep](checks/README.md#off-centre-follow-up) still found 1,001 unbacked lines out of 8,808 blocked shots. They are recorded for the next art pass.

## East deck investigation

A separate [single-plan departure test](east/README.md) reproduces two missed departures in 1,788 synthetic starts. It includes a trial for the next navigation task. No server movement code changed in this release.

## Draw measurements

The [six fixed poses](timing.json) alternate build order. At 800 × 450 the test collected 1,728 frames per build across high, balanced and low detail. Each measurement ends after a synchronous one-pixel read. Median submission time was 0.3 ms in both builds. The two subgroups each contain 864 frames per build.

| Poses | Goldspoke median / p95 | Spokeguard median / p95 | Paired block median change |
| --- | ---: | ---: | ---: |
| Entrance, rear and bike | 4.7 / 7.0 ms | 4.8 / 6.8 ms | +0.05 ms |
| Bench, side and tool case | 3.2 / 4.6 ms | 3.3 / 4.8 ms | +0.10 ms |
| All six | 3.8 / 6.3 ms | 3.8 / 6.4 ms | +0.10 ms |

Other checks were running on this machine. These desktop measurements cannot predict performance on a particular device. Compare only the matched pairs within this run. Goldspoke’s original cost report used a different camera mix.

[Reproduce the checks](../../../../context/TECHNICAL.md#spokeguard-checks) or [pick up the next task](../../../../tasks/engineering/city-exploration.md#next-in-line).
