# Hemline · Cinder Library and 24 worlds

The [paired results](regression.json) compare [Rivetmark](../../rivetmark/checks/regression.json) and the final Hemline publication. All 24 served layouts matched after removing the revision. Only Cinder Library changed revision, from `f2d22f9c27f9` to `6376e44de51f`. The server files have different hashes. A separate comparison matched all 3,987 method signatures and bodies with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

Of 3,097 web assets, only `bookmark.js`, `yard.css`, their compressed copies and the current Binders’ stamp atlas image changed. The other 143 atlas images matched. Only `frontline-salvage` changed among 814 meshes, from 530 to 554 faces and 1,096 to 1,192 vertices. All 966 placements matched.

## Occupied views

The ribbon appears in the standard 1× Binders’ stamp view. **The original 2× bearing still crops out the ribbon.** Turning to −0.012 radians at the same spot shows more detail than stepping 59 cm back. These two alternate bearings are private tests based on the [earlier camera trial](../../rivetmark/ribbon/README.md).

Only the 1× stamp changed across 144 station captures. All 720 actor masks, 720 depth controls and 48 colour frames per renderer matched. The extra checks used 480 × 270 frames with a Cyan Fitter. From each camera a player walked 1.6 m straight ahead, or 2.1 m from the step back. To test whether the stitched edge painted over a character, we repeated the first two approaches with the character walking across the ribbon at −0.245 radians.

| Bearing | Zoom | WebGL changes while empty | With crossing actor | Canvas changes while empty | With crossing actor |
|---|---:|---:|---:|---:|---:|
| Standard | 1× | 931 | 21 | 726 | 18 |
| Standard | 2× | 0 | 0 | 0 | 0 |
| Turned | 1× | 769 | 17 | 668 | 13 |
| Turned | 2× | 2,700 | 59 | 2,300 | 53 |
| Step back | 1× | 465 | — | 379 | — |
| Step back | 2× | 1,686 | — | 1,527 | — |

All ten actor silhouettes matched in both renderers. Standing and crouching depth masks matched at three detail levels. Every colour difference belonged to the changed background. Nine WebGL pixels on the silhouette boundary changed in each 1× crossing view, and 16 in the turned 2× crossing view. Each touched at least one background pixel in its eight neighbouring positions. Canvas showed no overlapping colour changes.

## Movement and combat

Both teams reached five cover positions, both ramps and the ground bypass. Minimum start clearance from the tested cover was 3.25 m for Cyan and 3.816 m for Amber. The [previous Cinder checks](../../stitchrail/checks/regression.json) matched on 128 routes, 24 crossings, 16 room visits, 40 sight checks and 34 patrol legs. All 128 door returns finished within 2 mm. All 112 fixed visits and 16 pursuits finished without wall contact. Of 92,160 moving sight checks, 51,112 stayed clear and none changed.

The 32 timed paths matched across 21,232 samples. In 128 races Cyan entered the deck first 65 times, Amber 62 times and both tied once. Four one-tick openings remained.

All 256 centre rays stayed blocked at spawn. The [occupied room sweep](../../../../qa/BotNavigationChecks/CinderRoomDamage.cs) reproduced 760 damaging shots in 129,056 accepted shots per build. Each uniform roster used 128 directed pairs, 109 angles and four stance combinations. Amber 2 and Cyan 7 each hit the other in 120 cases. Amber 4 hit Cyan 7 in 52 and Amber 7 hit Cyan 5 in 88. No bystander intercepted a shot. Mixed or isolated tests of Amber 6 against Cyan 7 and 8 produced no damage in either direction.

All four 90-second rooms per build recorded three device users. Bot impacts against other bots varied from nine to seven in each run. These live observations used independent clocks. The controlled room sweep used identical inputs.

## Outpost controls and final stylesheet

Empty slot, Paper moth, Diamond key and Starling passed with keyboard and touch, including resume, reload and restart. Empty shelf and Patched window passed at 320 and 1120 px with one metre of travel, postcards, scenic return and direct exits.

The first candidate shortened Patched window from 288 × 117 to 288 × 95 on the 320 px phone. The final glyph correction restored 288 × 117 at both zooms. Empty shelf retained 288 × 136. Only the stylesheet and its compressed copies changed between candidates. The server assembly stayed identical. We kept its native results and repeated all browser and asset comparisons with the corrected stylesheet, SHA-256 `60e7fa17ed5a2fc98df490cb3c897eafc41b74bb4a7bf1fdbb1e9a07cce182cd`.

## All 24 worlds

| Matched check | Result per build |
|---|---|
| Access | 384 starts, 150 cover positions, 96 deck rays and 31 active rooms |
| Fixed visits | 2,368 arrivals in 1,963,292 updates and zero wall contacts |
| Pursuits | 384 arrivals, six existing contacts and no empty plans |
| Opening races | 3,072 outcomes |
| Moving sight | 276,480 positions and 2,211,840 checks with 596,852 clear |
| Guided walks | 22 walks, 76 stops, 9,002 matching frames and 98 saved states |
| Travel | 286 paths, 196,788 matching frames and 24 story returns |
| Renderer | 480 fixed views, 139,152 floor checks and 48 lighting headings |

Ambience and footsteps started off in Chrome. Saved choices returned on reload. We checked footsteps alone, silent turns, mute, hiding the tab and closing the waiting room preview.

The 160 Spindle Quay loft visits and 38,720 Frostwheel schedules matched without contact. Salt Archive retained six timing traces and 256 shelf orders, including the existing cabinet contact on step 47.

## Repeat

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/hemline_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7276, 7277, 7288, 7289 and 7296.

```powershell
python -B game/qa/hemline_checks.py .local-check/rivetmark-live .local-check/hemline-final-live .local-check/hemline-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/rivetmark-live .local-check/hemline-final-live
```

The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `explore` suite captures the ten occupied views. The `local` suite includes the outpost controls and the paired route and shot checks. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.
