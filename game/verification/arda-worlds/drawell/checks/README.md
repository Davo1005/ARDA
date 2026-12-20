# Drawell regression checks

The [paired checks](regression.json) compare Frond with Drawell outside the new well sequence. The saved server hashes and Salt Archive revisions identify the builds. The layout, 23 JSON map files and 144 atlas images matched byte for byte. Switchyard uses its built-in map.

## Salt Archive

* From all 16 starts the two teams could reach cover and traverse both ramps and the ground bypass. Native standing and crouched walks passed through Sample Hall, Imprint Hall and Core Gallery. The same 160 door returns, 96 shelter returns and two 49-leg bot patrols succeeded. All 23,366 sampled positions and 92,160 directional sight tests matched.
* All 124,696 stationary shots matched across builds. The uniform Wayfinder and Fitter groups landed 448 and 448 hits. No bystander intercepted a hit. No shot landed in either the mixed drawer group or the isolated duel at those same angles. In four 90-second bot rooms each, bots landed 58 hits on other bots in Frond and 55 in Drawell.
* Find the well kept its 42 visits, camera positions and clues at both widths. The Register walk passed with keyboard and emulated touch, including a journal resume and replay. Paper drawer and Dish reader both preserved zoom, export and return.
* WebGL and Canvas each matched 44 image pairs for the archive fixtures. Checks separated the drawer stripes and stamp details at three settings. All 144 depth masks held. Drawer visibility while turning was checked separately.

## Across 24 worlds

The route checks covered 150 cover positions, 2,368 bot visits and 3,072 distinct opening assignments. The 286 directed paths kept 196,788 camera frames. The 22 guided walks retained 76 stops and 9,002 guide frames. The fixed heading checks included 9,780 stop and direction pairs across selected walks.

The crew, cover and machine stops matched all 144 rendered frames at 800 × 450. Actor coverage at machine stops matched for all 144 standing and crouching probes. Both static renderers agreed on 480 frames with the same geometry. The atlas opened all 72 pairs at 320 and 1120 pixels wide, with travel and return. Ambience and footsteps began off. Saved choices, mute, camera-relative sound and hidden-page cutoff passed.

## Timing

[Inspections](inspection.json) used six stops and two drawer turns at 1× and 2×. Each reading includes WebGL finish and one pixel readback. The table gives Frond / Drawell p95 in milliseconds. All 72 still-frame hashes and 48 drawer masks matched.

| Camera set | High | Balanced | Low |
|---|---:|---:|---:|
| Fixed stops | 9.4 / 9.3 | 8.7 / 9 | 6.3 / 6.3 |
| Turning | 8.8 / 8.3 | 6 / 7.1 | 5.8 / 6 |

[Match playback](replay.json) used [Wellmark’s recording](../../wellmark/salt-archive.json.gz) with the [Counterfoil layout proof](../../counterfoil/performance.json). All 106 frames matched actor identities and all 16 image checkpoints matched actor coverage and static alpha. The sampled world and static images were byte-identical. Across 94 timed frames, using the median of three runs per frame, p50 moved from 0.9 to 0.9 ms and p95 from 1.57 to 1.91 ms. Static GPU p95 moved from 1.57 to 1.9 ms.

Desktop Chrome used 800 × 450. Timing varies with load. The separate GPU pass has its own timing queries. The inspection and match runs exclude the optional Explore animation, physical phone latency and display scanout.

## Reproduce

Serve the two builds locally with separate data folders. Use .NET 10, Python with Playwright, Pillow and NumPy, Chrome and Node. Keep the GPU free for the last two checks. Run the [paired script](../../../../qa/drawell_regression.ps1) at the repository root.

```powershell
./game/qa/drawell_regression.ps1 -Before .local-check/frond-brass -After .local-check/drawell-well -Old http://127.0.0.1:5081 -New http://127.0.0.1:6932
```

The script serializes independent checks and recreates the Salt native feeds used by the room tests. To rebuild the three compact reports from those results, run the [validator](../../../../qa/drawell_regression.py). Keep both package directories available.

```powershell
$work = '.local-check/drawell-regression'
python -B game/qa/drawell_regression.py $work "$work/native/sealed" .local-check/frond-brass .local-check/drawell-well "$work/verified"
```
