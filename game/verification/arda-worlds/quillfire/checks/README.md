# Quillfire checks

[The paired results](regression.json) compare the Pinwing and Quillfire publications. Only Coalclay’s scene revision changed, from `11686c511c4a` to `3dabd3d85454`. The client changes were confined to `drying-yard.js`, `rekindle.js`, `quillfire.js` and their compressed copies.

## The kiln and its approaches

* The firing test samples Feather kiln and Cold kilns at 1× and 2× on WebGL and Canvas. Each cold → lit → cold cycle must change at least 20 pixels, then restore the exact initial frame. `coalclay.controls.images` gives the changed-pixel count and bounding box between publications for each cold or lit view. The new artwork changed 24,691 to 46,388 pixels per frame. The eight cold-to-lit comparisons still changed exactly the same number of pixels in the same bounds on both builds, ranging from 1,244 to 5,007 pixels.
* At 320 and 1120 CSS pixels, 27 original kiln choices per layout retained their cues, cameras and return paths. Six tile runs on WebGL and Canvas exercised touch, keyboard, both motion preferences, retry, replay and return. All three downloaded postcards matched the frame displayed at capture and were byte-identical across builds. Both Cold kilns and Drying yard returned to the original panel. The Kiln walk still reaches Carriage arch, Potter’s wheel and Apricot courtyard with keyboard or emulated touch. Hiding, resuming, reloading, restarting and restoring a previously saved Rosevault stop passed.
* The paired native runs cover 59,987 samples and 512 races including both entrances, both teams and both mark choices. The 32 approaches, ten steering traces and 12 production trials agreed. All 92,160 sight checks agreed, including 4,012 clear lines. The original scripted waypoint still triggers one replan. A 6 mm adjustment to that test input still avoids it. Four additional Coalclay room runs per build checked device use and bot impacts.
* Amber and Cyan runners followed their 60 Hz east approach records toward marks A and B. The observer at (16.78, 1.4, −23) watched five points per run along the original three kiln headings, then exchanged views with the runner at every point. The stance and detail variations are render controls, using the 20 Hz sampled stride and the original movement heights. Across 80 approach and reverse views, 480 WebGL masks and 160 Canvas masks showed the opponent. Four views blocked by Apricot House remained hidden in 24 WebGL and eight Canvas masks. All 672 masks matched the prior build. These use the same 480 × 270 game projection in both builds. The story’s zoom and flame are checked separately.
* Another 720 moving gate masks repeated exactly, including 126 fully hidden, 171 partially visible and 423 with unchanged pixel counts relative to the clear-depth control.

## Across the 24 worlds

Both teams kept 384 starts, 150 cover positions, 2,368 bot visits, 384 pursuits and 3,072 opening races. The general bot checks exercised 31 rooms. All 8,296 pursuit plans contained steps. Seven pursuit contacts were recorded in each build. All 286 paired paths retained 196,788 frames. The 22 guided walks retained 76 stops, 9,002 frames and 98 saved states. The 24 story exits, 144 atlas photographs, 144 station frames, 720 station actor masks, 480 static frames, 139,152 floor samples and 48 lighting headings passed. Ambience and footsteps start silent. Saved choices, footsteps alone, navigation, mute and the waiting room were tested in Chrome.

## Reproduce

Use two separately served games with isolated databases. From the repository root, use PowerShell, .NET 10 SDK, Node, Python, Pillow, Playwright and Chrome. Substitute the publication paths and ports for your local games.

```powershell
./game/qa/quillfire_checks.ps1 -Before .local-check/pinwing-live -After .local-check/quillfire-live -Old http://127.0.0.1:7101 -New http://127.0.0.1:7200 -Scratch .local-check/quillfire-repeat
```

The script reruns both versions and writes `verified/regression.json` inside the scratch folder. The recorded run reused [Pinwing’s verified general controls](../../pinwing/checks/regression.json) after matching the full client manifest, server hash, station, route and opening fingerprints, movement, pursuit, room observations and audio. The Coalclay checks ran directly against both games. Timing-dependent room counts and the exact points where the control inputs reach their stops can vary. Touch measurements use Chrome emulation.
