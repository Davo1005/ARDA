# Quillbend regression checks

[Measurements](regression.json) compare the Imprint and Quillbend publications. Ink Junction moved from revision `ef3c98fd69e7` to `b8a91a200650`. The arena collision data, 144 atlas images and game renderer matched. The 22 guided walk modules differ in one support point. The Book walk now turns at x −13.40, z 20.20, 15 cm farther towards the open lane. The following waypoint still has x −13.55.

## Gameplay

- The 24 maps preserved 384 team starts, 150 cover locations, 2,368 completed bot visits and 3,072 opening races. We also exercised 31 live bot rooms per version. Room outcomes are checked against activity thresholds since the timing of live bots can vary.
- The walk and path checks matched 9,002 camera frames through 76 stops, plus 196,788 frames along 286 directed paths. All 24 story returns worked. The waiting room went silent on exit. Fresh background and step audio stayed off. Saved sound settings, independent step playback, muting and hidden-page cutoffs passed.
- In Ink Junction, 92,160 moving sight samples matched, including 17,768 open views. The native routes covered 17,468 positions and two ten-leg patrols. All 115,976 stationary shot recipients and damage results matched. Moving C5 and A7 produced 236 hits and eight misses in each of the duel and occupied sets. A clear sliver of clothing does not guarantee an open torso shot.
- The shared 24-map test matched all 720 actor masks, their clear-depth references, 144 static views and 48 character frames per renderer in WebGL and Canvas. The static renderer control separately checked 480 frames and 139,152 floor samples.

## What changed at the rail

WebGL at 480 × 270 compared 3,576 additional Ink Junction actor masks at three detail levels, with shadows excluded and native ground y = 0. Both versions had 3,192 nonempty masks and 384 blocked masks, with zero changes of state. The tram, cabinet, signal, cover and moving C5/A7 controls matched exactly. The moving set used both mark assignments and both directions at ticks 0–60. The extra crouched targets are render controls. All 125 local floor probes matched.

The two painted quills sit above the pavement and below the walking plane. They covered small parts of shoe soles in 621 masks. Removing just the pavement paint in a test browser while retaining the rail artwork restored every affected alpha hash. All differences were within the lowest five rows. The largest single change involved 44 pixels including partial alpha. At most 26 pixels disappeared completely. The greatest proportional loss was 17 of 2,285 visible pixels (0.744%).

![Four shoe sole comparisons showing original alpha, new alpha and absolute difference](soles.png)

Each row shows Imprint, Quillbend and absolute difference at 4× nearest-neighbour scale. The rows show the largest changed area, most fully lost pixels, a standing example and greatest proportional loss. Exact poses and target indices are in `masks.crops`.

## Repeat

From the repository root with .NET, Node, Python with Playwright, NumPy and Pillow, and Chrome installed, serve the two corresponding publications separately. The default paths are `.local-check/imprint-press` and `.local-check/quillbend-rail` with local ports 5081 and 7012.

```powershell
./game/qa/quillbend_checks.ps1
```

Use `-Before`, `-After`, `-Old` and `-New` for other package paths and origins. Results go to `.local-check/quillbend-checks/verified`. The measurements cover the recorded desktop browser, sample positions and graphics settings. Other devices may rasterize fine edges differently.
