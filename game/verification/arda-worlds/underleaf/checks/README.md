# Underleaf regression checks

[Results and build hashes](regression.json) compare Drawell with Underleaf. The shared layout, 23 JSON map files and 144 atlas images matched byte for byte. Switchyard uses its built-in map.

## Rain Gardens

Both teams reached cover, ramps and the ground route. Each team walked through the Water Measuring Hall, Seed Hall and Seed Exchange standing and crouched. The same 160 doorway and 96 shelter returns passed. Each bot patrol completed 39 legs. All 38,094 recorded positions and 92,160 directional sight samples matched.

All 116,412 stationary shots matched across builds. The uniform Wayfinder and Fitter groups landed 804 and 804 hits. No bystander intercepted a hit. The C4 to A6 controls remained clear of damage with mixed models, with A3 removed and with only the opponents present. In four 90-second bot rooms each, bots landed 39 hits on other bots in Drawell and 57 in Underleaf.

The four stops from the seed packet cabinet to the cosmos bed worked with keyboard and emulated touch. The walk resumed from the journal, returned from a detour, replayed and restored its completion state. The Hidden tray and Rain gauge close-ups preserved both zooms, postcard export and return. WebGL and Canvas matched all 56 equipment image pairs. The gauge and tray retained all 108 tested actor masks.

## Returning to other routes

* The Salt Archive orchard kept all 240 states across six runs, including 320 and 1120 pixel widths, both renderers, motion and reduced motion. Each build saved six verified postcards. The downloaded image matched its own live frame. The earlier Find the well path retained all 42 visits at both widths.
* The 24 maps retained 150 cover positions, 2,368 bot visits and 3,072 distinct opening assignments. The 286 directed paths matched across 196,788 frames. The 22 guided walks kept their 76 stops and 9,002 camera frames. Selected walks also passed 9,780 checkpoint and heading combinations.
* All 144 crew, cover and machine frames and 144 actor probes matched. The static renderers agreed on 480 frames. Both widths opened all 72 atlas pairs, travelled to the selected poses and returned to the starting view. Each of the 24 original story buttons opened its first stop and restored the same starting view.
* Ambience and footsteps began off. Independent preferences persisted. Mute and the hidden-page cutoff stopped audio.

## Cost on desktop Chrome

[Inspections](inspection.json) used six Rain Gardens views at 1× and 2×. Over 288 samples per build, the median moved from 5.5 to 6 ms and p95 from 7.7 to 8 ms.

[Match replay](replay.json) used [Afterrain’s 16-seat recording](../../afterrain/rain-gardens.json.gz) with [Dripline’s layout proof](../../dripline/performance.json). All 143 frames matched actor identities and all 16 image checkpoints matched actor coverage and static alpha. The sampled world and static images were byte-identical. Across 131 timed frames, using the median of three runs per frame, p50 moved from 0.7 to 0.7 ms and p95 from 1.65 to 1.15 ms. Static GPU p95 moved from 2.13 to 2 ms.

Both tests used 800 × 450 on High. CPU wall time includes WebGL finish. Static GPU time came from a separate run. The results include scheduling noise and exclude the optional Explore animation, physical phone latency and display scanout.

## Saffron follow-up

[Underleaf’s 230-shot control](saffron.json) repeated the [Skiff poses](../../skiff/native/after-saffron-readability-summary.json) with the released server. All 90 hits on C5 and the original cover contacts agree. The six former gaps now have surface intersections. The [374 finer samples](../../wayfern/saffron/README.md) between the 50 mm steps need their own test.

To reproduce, set `$game` to the absolute path of the published server directory. Use the before phase to record the current baseline.

```powershell
$dir = '.local-check/underleaf-edge'
New-Item -ItemType Directory -Force "$dir/sealed" | Out-Null
dotnet build game/qa/skiff_arrivals.csproj --artifacts-path "$dir/obj" -c Release -p:GameDir="$game" -o "$dir/bin"
dotnet "$dir/bin/BotNavigationChecks.dll" "$game" "$dir/before-native.json"
node game/qa/skiff_arrivals.mjs $game $dir before
```

## Reproduce

Serve both builds locally with separate data folders. Use the .NET 10 SDK, Python with Playwright, Pillow and NumPy, Chrome and Node. Keep the GPU free for the last two measurements. The [runner](../../../../qa/underleaf_regression.ps1) serializes the independent checks. Run from the repository root.

```powershell
./game/qa/underleaf_regression.ps1 -Before .local-check/drawell-well -After .local-check/underleaf-bed -Old http://127.0.0.1:5081 -New http://127.0.0.1:6942
```

The [validator](../../../../qa/underleaf_regression.py) rechecks the saved samples and regenerates the three reports. Keep both package directories and the scratch captures available.

```powershell
$work = '.local-check/underleaf-regression'
python -B game/qa/underleaf_regression.py $work "$work/native/sealed" .local-check/drawell-well .local-check/underleaf-bed "$work/verified"
```
