# Brassline · Rosevault

[Open the Armenian comparison](index.html) offline. Choose any of eight views, switch between standing and crouching, and drag the divider. The diagram below the pictures lets you slide the player's footprint sideways to see how close the cabinet is.

[In the game](http://127.0.0.1:5081/?world=yerevan) choose **Skip trailer → Explore world → Station walk**. Hide the guide. Keep the family portrait on the right, move half a step left onto the green band and walk past the relay. Coming back from the square, look to the right for the same brass star.

![The open side of the relay](views/after/webgl/start.webp)

## The passage

At the cabinet, walking straight from the station start leaves 25 mm between the player and the corner. The line is 440 mm to the west. Its centre has 465 mm of room. The painted side and floor share one decorative mesh with 204 faces and 756 triangles. They write colour without changing the depth used to draw people. All 131,300 original triangles have the same buffer hash. The other 23 districts retain their previous map revisions.

* [Movement](routes/README.md) covers the original guide, 48 approach tests, 7,456 additional offset trials and four unguided return journeys. The desktop and emulated portrait runs stayed at least 454.9 mm clear along the cabinet. The separate native approach including the diagonal left 444.9 mm. Both teams completed 800 original and 128 new bot goals without contact.
* [Comparison](views/comparison.json) includes 53 cameras per build and renderer. The original 16 platform frames match the archive. The clockmaker control stayed identical. [Eight additional views](views/fallback/comparison.json) use the ridge when the skyline photograph fails. The [144 atlas plates](atlas.json) are unchanged.
* [24-world checks](checks/README.md) cover 384 starts, 150 cover positions, 2,368 visits and 22 guided walks. The local tests retained all 6,144 visibility masks, 603 ground samples and 470,880 stationary shot outcomes. The background and footsteps start silent and respect saved choices.
* [Player build](release.json) verifies 1,224 packaged files and 1,132 served assets per port. [Both local journeys](live.json) reached all three stops, restored progress and replayed. A physical phone and human wayfinding study remain untested.

## Two cover problems remain

The [diagnostic replay](edges/README.md) matched 23,544 room shots and 332 contact records per build. At ten Rosevault corners, 120 angled shots reached the target radius with no rival pixels in WebGL. Eighty intersected a decorative surround before the radius. Forty cleared the surround and missed the posed model. The room did not report a solid between the shooter and the near side of the radius. In Coil Market, counter 90 blocks shots across its entire footprint even when a standing player can see over it. The release keeps movement and damage rules unchanged.

## Local frame timing

[Chrome replay](timing.json) measured synchronous completion at 800 × 450. Each view has 96 paired blocks of six frames, with both page creation orders, alternating leads, three detail settings, standing at 1× and crouched at 2×. Median paired change across all blocks was zero. The p95 increased by 0.2 ms.

| Camera | Median ms, before → after | p95 ms, before → after | Median paired change, ms |
|---|---:|---:|---:|
| Platform start | 10.7 → 9.8 | 15.6 → 15.8 | 0 |
| Return | 10.3 → 10.55 | 16 → 16 | 0.1 |
| Upper compass | 10.05 → 10 | 15.2 → 15.2 | 0.05 |
| Case at an angle | 11.05 → 10.95 | 15.1 → 15.1 | -0.05 |
| Clock control | 8.3 → 7.95 | 15.1 → 15.3 | 0.025 |
| All 2,880 draws per edition | 10.1 → 9.9 | 15.4 → 15.6 | 0 |

## Terrace and glaze

[Isolated draws](terrace.json) compare the full scene with two temporary browser variants. One omits 1,476 triangles of roofs and trees. The other omits 1,119 triangles of jar paint. Each keeps the full baked shadow texture and light bounds of its own background. No variant ships. Each row uses a standing 1× camera at high detail with 12 matched six-frame blocks per order. The three pages take turns leading. The repeat reverses both page creation order and background sequence. Positive values mean the full scene took longer. All entries are median paired differences in milliseconds.

| Camera | Sky | Slope | Slope reversed | Paint | Paint reversed |
|---|---|---:|---:|---:|---:|
| Gate | panorama | 0.8 | 0.4 | -0.275 | -0.2 |
| Jar | panorama | 0.7 | 0.325 | 0.275 | 0.9 |
| Gate | fallback | 0.175 | 0.075 | -0.15 | 0.075 |
| Jar | fallback | 0.05 | 0.525 | -0.675 | 0.475 |

At the gate with the panorama, the distant slope added 0.8 ms and 0.4 ms in the two orders. At the jar with the panorama, the glaze added 0.275 ms and 0.9 ms. At the jar with the fallback ridge, the glaze changed sign between runs. The 12-block samples leave the cost uncertain. Retain both details and repeat on the target device.

## Repeat

Use Python 3.11+, Pillow, Playwright, Chrome, Node and the .NET 10 SDK. Publish [Claywing](https://github.com/Davo1005/ARDA/commit/5178699f61be27873e91cec275a9e66dd05f855d) and Brassline separately. The example assumes temporary servers on 7101 and 7155. Use the linked movement, cover and world reports for the native replays. The offline viewer check verifies 228 photo hashes, all 128 gallery images at each width and the full clearance slider.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7155'
$out = '.local-check/brassline-review'
python -B game/qa/brassline_views.py $before $after "$out/views"
python -B game/qa/brassline_cost.py $before $after "$out/timing.json"
python -B game/qa/brassline_terrace.py $after "$out/terrace.json"
python -B game/qa/brassline_viewer.py --screens "$out/gallery"
python -B game/qa/refresh_sector_atlas.py $after game/verification/arda-worlds/claywing/atlas.json "$out/plates" yerevan
```
