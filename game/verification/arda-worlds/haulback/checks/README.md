# Haulback regression checks

These [results](regression.json) compare Wayfern and Haulback using their published server files and Kestrel Cableway map revisions. They cover play and the earlier Explore stops. The new return journey has its own checks.

## Through the gondola yard

* Both teams entered the winch hall, parked inspection carrier and dispatch office while standing and crouched. [Kestrel’s native routes](kestrel.json) include 32 opening paths with 18,472 recorded samples, 192 door returns, 32 crossing traces and 25 patrol legs per side.
* All 92,160 directional sight tests matched. In the occupied 16-seat starts we fired 109 horizontal aim angles for each pair and stance combination, covering both directions. In each build, 168 of the 55,808 accepted shots did damage. The same recipients took each hit. Amber 6 hit Cyan 7 in 120 samples. The reverse accounted for the other 48. No third player was hit. This is a fixed-position Fitter test. The moving views below exercise a different part of play.
* Two classic and two gun-game rooms ran for 90 seconds per build. Each had a stationary host and three bots. The bots landed 46 hits on opposing bots in Wayfern and 62 in Haulback. Impact counts can vary between simulations.
* The 6,708 paired observations preserved body coverage and natural colour. They include 24 two-sided fixture walks, both mark assignments and controls that hold one participant still. Chrome rendered 800 × 450 and 360 × 204 without small-screen smoothing, then 360 × 204 with smoothing. The 169 saved PNG frames match byte for byte.

### A pixel before the shot

For Cyan 7 and Amber 6 the first clear torso line begins at tick 7 and closes at tick 40 at 60 Hz. In the aimed view at 800 pixels, one coloured pixel appears at (403, 226) on tick 3. Replacing the interpolated feet with the exact server position removes it. With Cyan 7 parked, one pixel appears at (407, 226) on tick 45. Replacing the interpolated yaw removes that one. Neither pixel establishes a clear torso line. See `kestrel.visibility.pixelControls` for the measured coordinates, angles and isolation controls.

## Walking and Explore

All 24 maps retained both teams’ access to cover, ramps and ground bypasses. The bots matched 2,368 visits. Opening summaries and routes matched across 3,072 starting assignments. All 286 directed paths, 22 guided walks and 76 guide stops kept their camera paths, including 196,788 directed-path frames and 9,002 guided frames. The 9,780 heading controls include 540 on Kestrel.

* The cover, crew and machine views passed walkable clearance tests. All 144 raw camera frames matched at 1× and 2× across the 24 maps. Standing and crouched actors remained visible from each machine view at all three detail levels.
* The atlas loaded the 72 pairs of photographs on each build at 320 and 1120 pixels wide. Travel and return passed. The Carrier walk supported interruption, resumption, replay and reload at both widths. Rescue watch and Return flash kept their returns.
* Both widths completed 56 Signal car actions each, including all eight messages, retries, manual zoom and reduced motion. The earlier camera positions and viewport heights matched. The lamp repeated its original short, long, short pattern. Each of its 40 saved WebGL and software frames matched byte for byte. Ambience and steps started silent, respected saved settings and stopped on navigation.

## Timing

[Six inspection cameras](inspection.json) at 1× and 2× produced 288 readings per edition at 800 × 450 on High. Median frame time moved from 4.7 to 4.8 ms and p95 from 7.9 to 7.9 ms.

Actor identities matched in all 141 frames. Each of the 20 image checkpoints preserved colour and actor coverage, including the close samples around frame 101. Taking the median across three runs at each of 129 timed frames, p50 moved from 0.7 to 0.6 ms and p95 from 1.2 to 1.2 ms. Static GPU pass p95 moved from 2.03 to 1.99 ms in the separate diagnostic.

The [match replay](replay.json) uses [Windbreak’s 16-seat recording](../../windbreak/kestrel-cableway.json.gz) with its [capture receipt](../../windbreak/performance.json). The paired CPU samples include WebGL finish. GPU pass times come from a separate diagnostic. Desktop Chrome used Intel UHD Graphics 770. Timings include scheduling noise. The touch layout was emulated and physical handset latency remains unmeasured.

## Reproduce

Start the two isolated published packages with separate profiles. Use the .NET 10 SDK, Python 3.10+, Playwright, Pillow, NumPy, Chrome and Node. Run the [PowerShell checks](../../../../qa/haulback_regression.ps1) from the repository root with a fresh scratch directory. The runner serializes the checks that we ran concurrently when independent. Leave the GPU idle for the last two browser passes.

```powershell
./game/qa/haulback_regression.ps1 -Before .local-check/wayfern-release -After .local-check/haulback-landing -Old http://127.0.0.1:5081 -New http://127.0.0.1:6910
```

The [actor checks](../../../../qa/haulback_regression.py) use [Highbeam’s capture routines](../../../../qa/highbeam_visibility.py) directly to compare the two installed versions of the same artwork. The [world sweep](../../../../qa/haulback_regression_views.py) reads raw 800 × 450 frames and compares actor probes at 480 × 270. To regenerate only the four compact reports from completed scratch data, run the validator.

```powershell
python -B game/qa/haulback_regression.py .local-check/haulback-regression .local-check/haulback-regression/verified
```
