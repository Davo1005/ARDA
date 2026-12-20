# Detent gameplay checks

[The paired results](regression.json) compare Pinion with Detent. All 23 map files, the shared layout and 144 atlas images matched byte for byte. The renderer changed the revision identifier for 11 maps. The other 13 kept their original revisions, including Salt Archive. The report records both renderer and server hashes. Its release `revision` field identifies Rosevault.

## Actor rendering

* At each of 24 machine stops, real walking input positioned a target a little over two metres ahead. Five combinations of team, model and weapon included Amber slot 18 and Cyan slots 18 and 33 from the Salt recording. The standing and crouching poses used a fixed stride and three detail levels.
* At 480 × 270, all 720 WebGL actor alpha planes matched across builds. The 720 reference planes with scene depth cleared also matched. One rotating loadout per world was drawn in colour with and without the actor. All 48 WebGL and 48 Canvas frames matched their counterpart in the same renderer. The actor contributed pixels in every occupied frame.
* [The market corner test](../../../../qa/pinion_regression_lane.py) used both directions, both player stances and both target stances on 15 lines. All 360 depth-tested masks and their references matched across builds. The corner hid 66 actors completely, reduced pixel coverage in 237 samples and left the full count in 57. Of those 57, 24 also retained every reference alpha value.
* Cover, crew and machine cameras matched in all 144 ordinary and magnified views. The environment tests checked 480 static frames, 139,152 floor readings and 48 headings for culling and caching.

## Movement and controls

Both teams retained all eight starts, 150 cover positions across the maps and both ramp and ground routes. Native checks covered 31 bot rooms per build, 2,368 destination visits and 3,072 opening races. Rosevault kept 45,664 visible lines among 92,160 moving samples.

The route checks matched 196,788 frames on 286 directed paths and 9,002 frames on 22 guided walks with 76 stops. The heading checks covered 9,780 cases. All 24 story exits restored their original views. Atlas browsing and the station walk passed at desktop and emulated phone widths.

The clockwork bird retained 32 visits in each of six runs, including replay and reset. WebGL ran with normal and reduced motion. Canvas ran with reduced motion. All six downloaded postcards matched the live frame and their corresponding file in the other build. Background audio and footsteps remained off by default. Opt-in settings persisted, footsteps played independently, and muting, navigation and leaving Explore in the waiting room stayed silent.

## Reproduction

Use the .NET 10 SDK, Node, PowerShell, Python with Playwright, Pillow and NumPy, and Chrome. Serve the two published packages locally with separate data directories. Run the [paired checks](../../../../qa/detent_checks.ps1) at the repository root.

```powershell
./game/qa/detent_checks.ps1 -Before .local-check/pinion-clock -After .local-check/detent-still -Old http://127.0.0.1:5081 -New http://127.0.0.1:6972
```

The runner serializes the independent checks. The [validator](../../../../qa/detent_checks.py) can also verify saved captures offline with both packages present.

```powershell
$work = '.local-check/detent-checks'
python -B -X utf8 game/qa/detent_checks.py verify $work .local-check/pinion-clock .local-check/detent-still "$work/verified"
```

These are functional comparisons in desktop Chrome. They do not measure frame time or physical phone performance.
