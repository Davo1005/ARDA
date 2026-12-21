# Quillmark · Coalclay and 24 worlds

The [paired results](regression.json) compare [Bowline](../../bowline/checks/regression.json) with the final Quillmark build. Only Coalclay changed revision, from `05028e5ea9dc` to `cee78a617c3c`. The 24 arena responses matched after removing the revision. A separate comparison of the two published assemblies matched 3,987 method bodies with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

## Potters’ van

Of 3,097 web files, only `rekindle.js`, `yard.css`, their compressed copies and two atlas photos changed. The other 142 photos matched. The scene checks covered 814 meshes and 966 placements. Only `frontline-salvage` changed. Of its 1,232 faces and 3,098 vertices, 30 faces and 164 vertices moved. Both stamps retained their materials, winding and depth. The test reconstructs the new coordinates from the old for every vertex of each feather, hinge and notch. The other 1,202 faces stayed in place.

Only the two Mended jar views changed across 144 station frames. The 720 actor masks, 720 depth controls and 48 occupied colour frames per renderer matched. The close checks placed a Cyan Fitter 1 m ahead at the reverse approach and Drying yard, 1.7 m elsewhere. Each pose clears the surrounding blocks by more than the 0.45 m player radius. Seven bearings, two eye heights and two zoom levels produced 28 paired frames at 480 × 270. All actor silhouettes matched in WebGL and Canvas.

| Changed pixels, empty / occupied | WebGL | Canvas |
|---|---|---|
| Mended jar, standing 1× | 1,229 / 469 | 1,069 / 384 |
| Mended jar, crouched 2× | 4,602 / 2,638 | 4,357 / 2,483 |
| Reverse approach, crouched 1× | 2,707 / 345 | 2,488 / 260 |
| Reverse approach, standing 2× | 0 / 0 | 0 / 0 |
| Drying yard, both heights and zooms | 0 / 0 | 0 / 0 |

From x −19.83, z −21.64, facing west, crouching at 1× shows the new key. The close standing 2× view still crops it. The rack in the drying yard is a separate, unchanged engraving.

## Combat and access

Both teams reached cover, climbed to 1.4 m and returned to ground level. Minimum cover clearances across the eight starts per team were 11.895 m for Cyan and 2.575 m for Amber. All 80 fixed visits and 16 pursuits completed without wall contacts. The 92,160 moving sight checks retained 4,012 clear samples.

The 32 timed paths matched at all 25,213 samples. First deck entries were 49 Cyan, 78 Amber and one tie. Both sides kept all 30 patrol legs, with 224 door checks across 32 seat assignments, 56 workshop rays and 12 arch turns. The lateral approach took 597 ticks in both builds, one more than the historic Kilnthread trace. Keyboard and touch completed Carriage arch, Potter’s wheel and Apricot courtyard. The Cold kilns and Drying yard panels passed at 320 and 1,120 pixels, including postcards, departures and returns.

None of the 669,696 sampled stationary opening shots dealt damage. The sweep covered 128 directions, 109 aim offsets and four stance choices across uniform, mixed and isolated fixtures. The four independent 90-second rooms showed three device users each. Bot impacts rose from seven in each baseline run to 14–16 on the candidate. We checked both game modes at eight fixed schedules, crossing both server assemblies with both content trees. All four combinations matched on every schedule, including player state, impacts and winners. Changing the clock alone produced 2–16 bot impacts. The original free-running intervals were not recorded.

## Touch recut

Across 3,104 publication files, only the stylesheet, its compressed copies and the generated endpoints manifest changed after the first preview. We reused the identical server results and repeated the browser controls, walks, stations, geometry and manual views. The first audio run timed out while switching to footsteps alone. The isolated rerun passed. The first crouched return at 2× had a colour difference with unchanged masks. Two fresh captures on each build matched exactly. The initial and confirmed hashes remain in `stations.preview.firstReadback`. The 85 comparisons include 28 manual views, 28 coverage files, 24 repeat captures and five scene and renderer reports.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/quillmark_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7288, 7289 and 7296.

```powershell
python -B game/qa/quillmark_checks.py .local-check/bowline-loft-live .local-check/quillmark-touch-live .local-check/quillmark-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/bowline-loft-live .local-check/quillmark-touch-live
```

If the optional sibling publication `.local-check/quillmark-live` is present, the driver checks the final package against that first preview as well. The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `explore` suite captures 28 fixed Coalclay views and two rounds of 12 additional captures. The `local` suite includes the outpost controls and the paired route and shot checks. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.

To include the optional preview frame comparison, run the next three commands before the full pair. Otherwise `stations.preview` remains empty.

```powershell
python -B game/qa/quillmark_checks.py .local-check/bowline-loft-live .local-check/quillmark-live .local-check/quillmark-repeat/preview --suite geometry --stage after
python -B game/qa/quillmark_checks.py .local-check/bowline-loft-live .local-check/quillmark-live .local-check/quillmark-repeat/preview --suite browser --stage after
python -B game/qa/quillmark_checks.py .local-check/bowline-loft-live .local-check/quillmark-live .local-check/quillmark-repeat/preview --suite explore --stage after
```
