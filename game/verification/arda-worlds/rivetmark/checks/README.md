# Rivetmark · Opal Viaduct and 24 worlds

The [paired checks](regression.json) start with the [final Potsherd client](../../potsherd/final.json). All 24 served layouts matched after removing the revision. Only Opal Viaduct changed revision, to `3f52c65e2d64`. The server files have different hashes. A separate comparison matched 3,987 method signatures and bodies with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

Of 3,097 web assets, only `trestle.js`, `yard.css`, their compressed copies and the current Broken span and Survey van atlas images changed. The other 142 atlas files matched. Only `survey-van` changed among 814 meshes, from 210 to 306 faces and 876 to 1,260 vertices. All 966 placements matched.

## Visibility

Broken span and Survey panels changed at both zooms. The other 140 station frames, 720 actor masks, 720 depth controls and 48 colour frames per renderer matched.

The four extra checks placed a standing Cyan Fitter on a walkable approach. At 480 × 270, the actor silhouette was identical in every case. Standing and crouched depth masks matched at three detail levels. Every occupied colour difference was within the area that changed in the empty scene.

| Camera | Walk | Renderer | Actor pixels | Changes while empty | Changes with actor | On actor edge |
|---|---:|---|---:|---:|---:|---:|
| Broken span | 1.9 m | WebGL | 15,003 | 153 | 59 | 0 |
| | | Canvas | 14,753 | 86 | 25 | 0 |
| Survey van | 2.5 m | WebGL | 9,892 | 82 | 59 | 3 |
| | | Canvas | 9,664 | 41 | 28 | 0 |
| Survey van | 1.5 m | WebGL | 21,946 | 82 | 29 | 0 |
| | | Canvas | 21,602 | 41 | 14 | 0 |
| Survey panels | 4.1 m | WebGL | 4,987 | 5 | 5 | 0 |
| | | Canvas | 4,818 | 1 | 1 | 0 |

Three WebGL pixels changed colour at the outer edge of the actor in the 2.5 m Survey van check. Each borders an unchanged silhouette boundary with a background neighbour. None lies inside the silhouette. The coordinates and four RGBA samples per pixel are in `stations.surveyVan.WebGL.boundary`.

## Walks and both stories

The rescue retained all 40 visits at each of 320 and 1120 px, including three retries, return and manual zoom. Footpath chart and Stranded car passed at both widths with postcards and both exits. The four-stop walk retained resume, reload and restart.

The Fly signal tour tested 16 steps at two zooms at 360 × 740 on touch and 1920 × 1200 on keyboard. Only the four Broken span frames changed. We measured 289 and 99 pixels at 2× and 1× on touch, and 3,234 and 942 on desktop. The other 60 frames matched. The kite animation retained all 484 geometry samples across launch, stall, soar and safe.

## Movement and combat

Both teams reached eight cover positions, both ramps and the bypass. Minimum clearance from the tested cover was 3.66 m for Cyan and 3.836 m for Amber. Results matched across 112 routes, 24 crossings, 12 room visits, 232 sight checks and 90 bot legs. All 192 door and 96 shelter returns finished within 2 mm. The 144 fixed visits finished without wall contact. All 16 pursuits finished, retaining one contact each for Cyan 7 and Amber 1. Of 92,160 moving sight checks, 11,616 stayed clear and none changed.

The [arrival comparison](../../../../qa/OpalArrivals/run.py) matched 31,640 positions on 32 paths and 3,904 moving shots. Each team entered first in 64 of 128 races. The median timing gap stayed at 13 ticks.

All 256 spawn centre rays stayed blocked. The extra occupied room sweep reproduced 1,512 damaging shots in 129,056 accepted shots per build. Each uniform roster used 128 directed pairs at 109 angles in four stance combinations. The same six directed pairs retained off-centre hits. No bystander intercepted a shot. The Cyan 8 pairings with Amber 3 and Amber 8 produced no damage in either direction in mixed or isolated tests.

All four 90-second live rooms per build recorded three device users. Gun Game bot impacts varied from 18 and 19 to 20 and 20. Classic recorded 13 in every run. The live samples use independent clocks. The paired shot tests above used identical inputs.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/rivetmark_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7276, 7277, 7288, 7289 and 7296.

```powershell
python -B game/qa/rivetmark_checks.py .local-check/potsherd-final-live .local-check/rivetmark-live .local-check/rivetmark-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/potsherd-final-live .local-check/rivetmark-live
```

The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `explore` suite captures the occupied views and Fly signal. The `local` suite includes the rescue and the paired route and shot checks. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.
