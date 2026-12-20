# Homewake regression checks

[Checks and release hashes](regression.json) compare Underleaf and Homewake. The 23 JSON maps, shared layout and 144 atlas images matched byte for byte. Switchyard uses a built-in map.

## Saffron Tideworks

Cyan and Amber visited the Gauge Hall, Tidal Apron, Salt Pan Footbridge and Salt Grading Shed both standing and crouched. They completed 128 doorway returns and 96 shelter returns. Each bot patrol covered 41 legs. The 30,438 approach samples and 92,160 directional sight tests matched, including 14,338 visible samples. In the gauge hall and on the quay bypass, both sides could hit the other on the first tick of clear sight. That was tick 23 while standing and tick 36 while crouched.

All 26,184 stationary shots matched between releases. Each of three uniform rosters landed 112 hits across 8,704 attempts. None of the direct centre shots hit and no bystander intercepted a shot. In four 90-second rooms per release, bots landed 58 impacts on other bots in Underleaf and 49 in Homewake.

The first Homewake run overlapped several browsers. It recorded 1,260 snapshots and eight bot impacts. The separate repeat above used the same four rooms with fewer simultaneous checks. Snapshot and impact counts depend on scheduling and serve as activity checks only. The deterministic checks compare the two builds at the same ticks.

The four-stop walk from Pan bridge through Grading screens and Salt trays to Tide gauge worked with keyboard and emulated touch, including the return from a scenic detour, replay and reload. Free the case retained its 35 visits at each width, 320 and 1120 pixels. Positions, zoom, crouch and framing matched. The maximum camera heading difference was 1.11 × 10⁻¹⁶ radians. Open latch and Missing vane kept their close-ups and return controls. The two renderers each matched 36 image pairs and checked 108 feature views and 24 gauge views. All 108 equipment-area actor masks matched.

## Other routes

* All six Salt Archive orchard paths retained their 240 states. The six Rain Gardens nursery runs preserved both seed orders and all 72 steps. The nine downloads on each build matched the corresponding live frames.
* The 24 maps kept 150 cover positions, 2,368 bot visits and 3,072 distinct opening assignments. The 286 directed paths matched over 196,788 camera frames. The 22 guided walks kept all 76 stops and 9,002 camera frames. Selected routes passed another 9,780 combinations of checkpoint and heading.
* The 144 station frames and 144 actor probes matched. Static renderers agreed on 480 frames. Both widths opened all 72 atlas pairs, travelled to their marked viewpoints and returned. Each of the 24 original story buttons restored the same starting view after a visit.
* Ambience and footsteps began off. Independent choices persisted. Mute and hidden-page controls stopped playback.

## Cost on desktop Chrome

[Inspections](inspection.json) used six fixed Saffron cameras at 1× and 2×. Over 288 samples per build, the median moved from 5.9 to 5.7 ms and p95 from 9 to 8.8 ms.

[Match replay](replay.json) used [Skiff’s 16-seat recording](../../skiff/saffron-tideworks.json.gz) with [Brinefall’s layout proof](../../brinefall/performance.json). All 143 frames matched actor identities and all 16 image checkpoints matched actor coverage and static alpha. The sampled world and static images were byte-identical. Across 131 timed frames, using the median of three runs per frame, p50 stayed at 0.8 ms and p95 moved from 1.7 to 1.5 ms. Static GPU p95 moved from 2.28 to 2.27 ms.

Both tests ran at 800 × 450 on High. CPU wall time includes WebGL finish. The fixed views also read back one pixel. Static GPU time came from a separate pass. These measurements include scheduling noise and exclude the optional Explore animation, physical handset latency and screen scanout.

## Reproduce

Serve both builds locally with separate data folders. Use the .NET 10 SDK, Python with Playwright, Pillow and NumPy, Chrome and Node. Keep the GPU free for the last two measurements. The [runner](../../../../qa/homewake_regression.ps1) serializes the independent checks. Run from the repository root.

```powershell
./game/qa/homewake_regression.ps1 -Before .local-check/underleaf-bed -After .local-check/homewake-quay -Old http://127.0.0.1:5081 -New http://127.0.0.1:6952
```

For the optional overlapping-load observation, keep the first run as `$work/after-busy-rooms.json` before repeating the Homewake encounters. The [validator](../../../../qa/homewake_regression.py) rechecks the saved samples and regenerates the three reports. Keep both package directories and the scratch captures available.

```powershell
$work = '.local-check/homewake-regression'
python -B game/qa/homewake_regression.py $work "$work/native/sealed" .local-check/underleaf-bed .local-check/homewake-quay "$work/verified"
```
