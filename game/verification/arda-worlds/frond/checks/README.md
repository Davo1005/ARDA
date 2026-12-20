# Frond regression checks

[The regression receipt](regression.json) identifies the Haulback and Frond publications by Cloudbell map revision and server hash. The [moving actor study](../masks/comparison.json) separately compares 17,712 poses with the earlier references. The comparisons here use Haulback as the direct baseline. Reusing Petal’s replay isolates rendering changes from differences between live bot rounds.

## Where the player can move

* Both teams retained access to the recorded cover approaches, ramps and ground bypass on all 24 maps. The route survey counted 150 cover positions. Bot routes matched across 2,368 visits and 3,072 distinct opening assignments. All 286 directed paths kept their camera traces through 196,788 frames. The 22 guided walks retained 76 stops and 9,002 matching guide frames. The separate heading checks exercised 9,780 checkpoint and direction pairs.
* [Cloudbell’s native comparison](cloudbell.json) covers 45,044 recorded positions. The four circuits cross the fern nursery, seed hall and rain chain court for both sides standing and crouched. The tests include 128 door returns, 96 shelter returns and 41 patrol legs per team. Heights and surface labels matched at 29,161 east-door positions spaced 5 cm apart.
* [Steering](steering.json) reproduced all 2,160 fixed-yaw trials at 30 and 60 Hz. Crossing via (8, 3) cleared every trial in both builds. Heading directly toward the door with a fixed view remained blocked in 100 trials. The controller can use eight keyboard movement directions. In both software postcard runs, the direct route stopped beside the cabinet at x = 10.685. The WebGL walks started at slightly different headings and cleared it. Both renderers cleared the bend. Turning to face the target cleared every direct control in the steering sweep.

## What changed on screen

All 144 stationary actor probes at machine stops across the 24 maps kept the same visible coverage. Across the 144 comparison photos at 800 × 450 only 3 changed, all in Cloudbell (cover 1×, machine 1×, machine 2×). With the Frond scene held constant, both builds’ static renderers agreed in 480 static frames, with culling and cache checks across 48 headings. They also agreed on materials and heights at 139,152 floor samples.

The pressure test covered 84 WebGL and 84 Canvas views across three quality levels. All 108 actor masks matched. The changed photographs include 10 WebGL and 8 Canvas views.

At 320 and 1120 pixels wide the atlas loaded all 72 photo pairs per build, with travel and return. The walk from Copper cups via Trough overflow to Propagation bench resumed, replayed and restored its completion state. Both widths retained all 53 Free the vent actions and the returns from Twin gauges and Roof vent. Rain Chain Court and the fern nursery exported 18 postcards per renderer. Every saved image decoded to the same pixels as its live view. Animated rain and reduced motion passed separately.

Both editions began with ambience and footsteps off and retained the selected sound controls. Mute and the hidden-page cutoff worked.

## Encounters and performance

All 92,160 directional sight checks matched. In each build, 252 of 55,808 accepted shots did damage. Amber 2 hit Cyan 2 in 4 cases, Cyan 2 hit Amber 2 in 176 and Cyan 8 hit Amber 1 in 72. No intervening player took a hit. Four 90-second Cloudbell bot encounters per build produced 68 hits on opposing bots in Haulback and 68 in Frond.

[Inspection timings](inspection.json) cover six stops at 1× and 2× on 800 × 450 High. Across 288 readings per edition, median frame time moved from 7.5 to 7.2 ms and p95 from 9.4 to 9.2 ms.

The [match replay](replay.json) uses [Petal’s 16-seat recording](../../petal/cloudbell-conservatory.json.gz) and [layout proof](../../petal/performance.json). Actor identities matched in all 142 frames. Each of the 16 image checkpoints preserved depth and actor coverage. Taking the median across three runs at each of 130 timed frames, p50 moved from 0.75 to 0.7 ms and p95 from 1.75 to 1.6 ms. Static GPU pass p95 moved from 2.23 to 2.64 ms in the separate diagnostic. Chrome ran on desktop Intel UHD Graphics 770 with simulated touch. CPU time includes WebGL finish. The GPU passes were measured in a separate run. Timing includes scheduling noise and excludes physical phone and display latency.

## Reproduce

Serve the two publications locally with separate profiles. From the repository root use the .NET 10 SDK, Python 3.10+, Playwright, Pillow, NumPy, Chrome and Node. Leave the GPU free for the final two timing checks.

```powershell
./game/qa/frond_regression.ps1 -Before .local-check/haulback-landing -After .local-check/frond-brass -Old http://127.0.0.1:5081 -New http://127.0.0.1:6922
```

The [runner](../../../../qa/frond_regression.ps1) serializes checks that ran in parallel where independent. [Stationary shots](../../../../qa/frond_regression_shots.py) reuse Kestrel’s occupied-room test with only the map constant changed in a scratch copy. The [validator](../../../../qa/frond_regression.py) checks matching builds and measurements and regenerates these five compact receipts.

```powershell
python -B game/qa/frond_regression.py .local-check/frond-regression .local-check/frond-regression/verified
```
