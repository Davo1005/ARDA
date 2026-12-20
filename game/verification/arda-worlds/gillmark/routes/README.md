# Gillmark · Fish gate return

The south post now ends flush with the west face of cover 99. Its timber lost 1.5 mm on that side, from x 45.3585 to 45.36. The opposite face stays at 45.5415. The north post, both feet, caps, doorway, collision and player movement stay fixed. The canopy adds 440 triangles and eight materials. `posts.json` gives both sets of bounds, the four displaced vertices, scene checksums and crossing intervals.

## What a player can do

The 2.04 m opening leaves 1.14 m for the centre of a 0.45 m radius player. A 1 mm sweep in the game’s SoloCamera found the same limits in both builds. Centres at ±570 mm pass in either direction. At ±571 mm they stop at the wall. Walking, crouching and sprinting at 30 and 60 Hz give 13,692 crossings and 24 blocked attempts per build.

Both teams repeat the market, booth detour, print workshop and two gates. The paired ledgers include 1,312 bot legs per build. Both gate returns retain their turn timing and cover. The nearest measured clothing clearance on these runs is 56.94 mm during ordinary movement and 18.54 mm at the peak hit reaction. An artificial stress pose beyond the game's reaction range still makes 18 contacts. The original 336 crossing trials also agree.

## Shot and camera checks

For each published server the harness fires 109 headings from each of 832 states. The full 90,688 results agree. Among the 89,884 cylinder entries, all 78,320 blocked lines still meet solid art. In the old sector, 30 of 11,564 successful lines crossed a sliver of timber before the opponent. In Gillmark all 11,564 are clear. The remaining 804 angles have no target entry. All 546 controls stay open, including 38 doorway offsets and 108 gap offsets. The 310 mm counter recess remains.

`comparison.json` gives the complete 30-case list in `headings`, with native recipients, depth and visible areas. The finite pulse reaches a torso on every one. A horizontal eye ray reaches an actor on 15 of them. Mixed stances account for the difference. A shot line and a centre pixel can diverge.

Each release was rendered separately in Chrome at 480 × 270 using WebGL and software Canvas. The 218 equipped views use the delivered scene and player loadout. For 836 body measurements the existing diagnostic hides only the held equipment. All 430 previously accepted directions in the 656 historical controls still show bodies. The 30 exact edge cases have unchanged body masks in both renderers. This comparison measures the tested projections, without making a hardware phone claim.

## Repeat

Use the repository root, Python with Playwright and Pillow, Chrome, Node and the .NET SDK. The HTTP roots must serve the corresponding publications. Both after passes use the final fish print on port 7211. Locally substituted ports are fine.

```powershell
$q = 'game/qa/gillmark_routes.py'
$pub = '.local-check/skythread-sky-live'
python -B $q routes before $pub
python -B $q shots before $pub
python -B $q browser before http://127.0.0.1:5081
$pub = '.local-check/gillmark-key-live'
python -B $q routes after $pub
python -B $q shots after $pub
python -B $q browser after http://127.0.0.1:7211
python -B $q seal .local-check/gillmark-nav/replay
python -B $q verify game/verification/arda-worlds/gillmark/routes
```

The final command works offline. The archive keeps SHA-256 digests and reuses the exact earlier traces in Skythread, Reedtip and their referenced controls. Both packages underwent fresh native, mesh and mask checks. The harness compares the raw room ledgers after substituting only publication identifiers. It requires all geometry outcomes and all mask records to match the earlier experiments, accounting for the new canopy triangle count. No test replaces the published post geometry. The offline verifier checks this correspondence and rebuilds the summary. Fresh browser rendering and room simulation require the publications.
