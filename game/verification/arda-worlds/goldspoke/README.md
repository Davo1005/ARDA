# Goldspoke · the courier's wheel

[Open the comparison in Armenian](index.html) from a local checkout. Choose the bike, the exit, the street turn or the maple window. Drag across the frame to compare Punchmark and Goldspoke. The white arrow on the plan marks the camera. The yellow line connects recorded stops on the keyboard return trip. [View 07](views/after/exit-s-1x.webp) is where both the painted road and the new wheel first fit inside the door.

In the [local game](http://127.0.0.1:5081/?world=montreal) select **Skip trailer → Explore world → Bicycle walk**. Walk from the market to the red bicycle. A mechanic salvages a spoke from the press on the left. On the right a courier rides out with medical supplies. Across the aisle, look above the tools. Walk through the rear door, turn left at the wheel and follow the markings to the glass studio. Look for the green awning on the return.

## Evidence

- [14 fixed views](views/README.md) cover the two walls, yard, studio and return. All 56 WebGL pairs and 22 Canvas pairs are available offline. Canvas couples standing 1× and crouching 2×. When an angle has no Canvas reference, the viewer switches to WebGL. The [viewer check](viewer.json) decoded all 156 files at both widths and compared each file with its recorded hash.
- [Routes and room play](routes/README.md) cover both teams and both input methods. The studio loop measured 54.82 m by keyboard and 55.53 m with emulated portrait touch. The [two local playthroughs](live.json) completed, reopened and restarted the four stops. There was no physical phone test.
- [Regression checks](checks/README.md) cover 384 starts, 150 cover pieces, 2,368 visits and 3,072 opening races. The same 22 guided walks and 76 stops remain. Background sound and footsteps start off and the player’s preferences persist. The local probes retained recipients on all 84,584 shots. The [results](checks/regression.json) include the coordinates of 42 older discrepancies between visible equipment and shot blocking. They remain a separate repair task.
- [Publication](release.json) against Punchmark `2fbcf311` changed only Frostwheel among the 24 map revisions. Both local ports served the verified files. The [atlas](atlas.json) retains the three original views in every world. Collision, shot logic, bot steering, controls, guide state and audio sources are unchanged. The [east lane](routes/comparison.json) includes a separate movement experiment. The game still runs the original route.

## Frame cost

[Alternating replay](timing.json) in Chrome at 800 × 450, with 1× standing and 2× crouched cameras at high, balanced and low detail. Each release rendered 1,728 measured frames across six views. The block comparison alternates which build draws first. It records the time through a synchronous pixel read. It does not predict a frame rate on a particular GPU or phone.

| Group | Frames per release | Previous median / p95 | Current median / p95 | Median paired change |
| --- | ---: | ---: | ---: | ---: |
| Entrance, bicycle, courier | 864 | 3.70 / 5.80 ms | 3.90 / 5.80 ms | +0.20 ms |
| Exit, threshold, loading fronts | 864 | 2.10 / 3.60 ms | 2.55 / 4.10 ms | +0.325 ms |
| Combined | 1,728 | 2.80 / 5.10 ms | 3.20 / 5.30 ms | +0.30 ms |

The new detail adds 1,097 triangles in the workshop and 1,454 in the yard. The loading fronts account for the larger increase in this replay. Check them first when tuning draw cost. Median submission time remained 0.3 ms in this run.

[Reproduce the checks](../../../../context/TECHNICAL.md#goldspoke-checks) or [continue the work](../../../../tasks/engineering/city-exploration.md#next-in-line).
