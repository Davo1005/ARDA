# Sunplume regression results

[Paired results](regression.json) cover Detent and Sunplume. Only Coalclay’s revision changed. The shared layout, 23 map files and 144 atlas photographs matched byte for byte. Switchyard uses a built-in map.

## Gate and kiln

* Both gate signs are present. The two observers on the cobbles stood at x −19.9 and +12.7, z −20.8. The other player followed C1 and C2 toward both marks at the native 60 Hz positions and headings. Stride came from the 20 Hz remote-player sampler. The test reversed the camera at every stop and posed the target standing and crouched across three detail levels. Crouching here is a render control on the same path.
* At 480 × 270 all 720 depth-tested WebGL alpha planes and the corresponding clear-depth references matched. The corner hid 126 actors completely, partly covered 171 and preserved the full pixel count of 423.
* Both entrances, both teams and both mark choices kept all 59,987 traversal samples and all 512 first-sight trials. Of 92,160 moving sight checks, 4,012 stayed clear. All 32 approaches and 10 closer steering traces matched. The original scripted waypoint still causes one replan. Shifting that test waypoint 6 mm cleared it on both builds. All 12 production-route trials passed.
* Four 90-second rooms per build recorded bot-to-bot impacts in both modes. These are live observations, so the numbers of hits vary. They are separate from the replay timings below.
* The original kiln circuit retained 27 camera and text checks at each of two widths. On the 320 × 568 emulated phone the lit kiln panel gained a third button. Its image height changed from 142.86 to 132.08 CSS px on its three visits. The prior controls remained reachable. The 1120 px view kept its height.
* The fire check selects the original fired kiln cameras, excluding tile views that also keep the flame lit. At 1× and 2× in WebGL and Canvas, 16 cold and lit frames matched across builds. Closing the vents restored the cold image every time. Both panels and the signed walk retained their return paths.

## Across the 24 maps

Both teams retained eight starting seats per map, 150 cover positions, both ramps and ground access. Per build there were 31 bot rooms, 2,368 destination visits and 3,072 opening races. All 22 guided walks retained 76 stops and 9,002 camera frames. The 286 directed paths matched at 196,788 frames.

The cover, crew and machine stops matched in 144 unoccupied views. Five loadouts yielded 720 actor masks. One additional colour pose per world with and without the actor produced 48 frames in WebGL and 48 in Canvas. Each matched the same renderer on the prior build. The 360 Rosevault corner masks, six clockwork bird runs and six postcard files matched. The environment checks covered 480 static frames, 139,152 floor readings and 48 lighting headings.

All 24 story exits restored their original cameras. Atlas browsing passed at 320 and 1120 pixels. Background audio and footsteps remained off by default. The checks verified saved opt-ins, independent footsteps, mute, hidden-page cutoff and silence in the waiting room after Explore.

## Performance

The [inspection](inspection.json) sampled six cameras at two zoom levels with alternating build order. Across 288 samples per build, the median changed from 4.1 to 4.3 ms and p95 from 7.7 to 7.8 ms.

The [game replay](replay.json) uses the [original 143-frame tape](gyumri.json.gz) from [Rekindle](../../rekindle/performance.json). Its decompressed SHA-256 begins with `433df372f345`. It covers 12.58 seconds with a host and 15 bots. Both packages rendered the same 800 × 450 frames on High. Three timed rounds alternated build order in blocks of 12 frames. A separate instrumented pass checked the drawing stages and sampled pixels. All 143 frames admitted the same actor IDs. At 12 sampled times, actor masks matched with and without scene depth. Both the static and complete scene comparisons found 2,851 of 4,320,000 pixels with a channel change of at least four levels. Static alpha matched.

After warm-up the median at each of 131 timestamps gave a whole-frame p95 of 2.10 ms for Detent and 2.60 ms for Sunplume. The median paired change was zero. Individual round p95s ranged from 2.45 to 3.95 ms before and 2.65 to 3.25 ms after. The instrumented pass recorded static GPU medians of 1.10 and 1.61 ms. The measured tail and GPU cost merit a repeat on target hardware.

The [four-round repeat](reverse.json) swapped the two package arguments. In that file `before` means Sunplume. In Detent → Sunplume order the whole-frame p95 went from 2.45 to 1.62 ms, reversing the first result. The static GPU median went from 1.83 to 2.03 ms. Both runs suggest more static GPU work. Whole-frame results vary with run order.

Both tests measure CPU wall time through WebGL completion. The fixed views also read one pixel. Scheduling noise affects small differences. The tests exclude physical handset latency and display scanout.

## Reproduce

Serve the two published packages locally with separate data folders. Use the .NET 10 SDK, PowerShell, Node, Python with Playwright, Pillow and NumPy, and Chrome. Run the [checks](../../../../qa/sunplume_checks.ps1) from the repository root. Leave the GPU free for the final two measurements.

```powershell
./game/qa/sunplume_checks.ps1 -Before .local-check/detent-still -After .local-check/sunplume-kiln -Old http://127.0.0.1:5081 -New http://127.0.0.1:6982
```

The [validator](../../../../qa/sunplume_checks.py) can also recheck the saved captures offline with both packages present.

```powershell
$work = '.local-check/sunplume-checks'
python -B -X utf8 game/qa/sunplume_checks.py verify $work .local-check/detent-still .local-check/sunplume-kiln "$work/verified"
```
