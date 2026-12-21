# Plimsoll · Cloudbell Conservatory and 24 worlds

The [paired results](regression.json) compare [Ripcord](../../ripcord/checks/regression.json) with the final Plimsoll publication. Only Cloudbell Conservatory changed revision, from `3ddfdd0fc170` to `d234cbf7f524`. All 24 served layouts matched after removing the revision. The server files have different hashes. A separate comparison matched all 3,987 method signatures and bodies with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

Of 3,097 web assets, only `vent.js`, `client.js`, `frontline-tour.js`, `yard.css`, their compressed copies and the current Signal relay and Glass dome atlas pictures changed. The other 142 atlas images matched. Only `frontline-salvage` changed among 814 meshes. All 504 original faces remain and all 966 placements matched. The six floats add five faces each, raising the vertex count from 1,068 to 1,188. Both sets follow the water levels at 1.493, 1.383 and 1.579 m. The top edge of the highest float is 16 mm below the gold stripe.

## Final camera

The first preview placed the right float under the expand control on a 320 × 568 phone. We compared all 3,104 publication files after the camera correction. Only `frontline-tour.js`, its two compressed copies and the generated web asset manifest changed. Server, layout and mesh checks carry over. We repeated browser, audio, rendering, occupied camera and walking checks on the final package.

The driver compares the published tour modules for all 24 crew, cover and machine views plus the 12 Cloudbell story views. Glass dome and its retry from **Two** at the Vent wheel are the only two destinations with the new 0.22 m height correction. All recorded positions, headings, choices and clues match. Ten manual Cinder Library poses at 1× and 2× retained the previous silhouettes and colour frames. The first turn while stepping has separate controls.

## Occupied views

Both standard Glass dome captures changed. The other 142 station images, 720 actor masks, 720 depth controls and 48 colour frames per renderer matched. We also used fixed 480 × 270 views of both tank faces. The centre cameras were at x = −22.3 and −16.7, z = −7.184, looking east and west. A Cyan Fitter advanced 1.5 m in the camera direction, or 1.8 m at Water point and 1.3 m at Signal relay. Each camera used ordinary standing or crouching eye height to isolate the painted floats from the automatic story framing.

| Fixed camera at 2× | WebGL changes while empty | With actor | Canvas changes while empty | With actor |
|---|---:|---:|---:|---:|
| Glass dome | 1,561 | 1,055 | 1,501 | 998 |
| Glass dome crouched | 425 | 0 | 410 | 0 |
| Front | 1,375 | 915 | 1,329 | 889 |
| Rear | 1,379 | 919 | 1,329 | 889 |
| Front or rear crouched | 484 | 0 | 438 | 0 |
| Water point | 300 | 254 | 235 | 202 |
| Signal relay | 2 | 2 | 2 | 2 |
| Twin gauges standing or crouched | 0 | 0 | 0 | 0 |

All 20 silhouettes matched in both renderers. Standing and crouching target masks matched at all three detail levels. The only changed occupied sample outside the empty differences was WebGL pixel (169, 54) at 1× on the crouched front camera. The green channel changed from 41 to 42 there. Both coverage masks read alpha 128. Every WebGL overlap touched partial coverage. Canvas overlaps stayed at the silhouette edge.

## Movement and combat

Both teams reached four cover positions. The tested start clearances were at least 3.523 m for Cyan and 5.424 m for Amber. The native checks matched on 128 routes, 24 crossings, 12 room visits, 136 sight checks, 16 detail rays and 82 patrol legs. All 128 door and 96 shelter returns finished within 2 mm. All 80 fixed visits and 16 pursuits finished without wall contact. Of 92,160 moving sight checks, 6,760 stayed clear and none changed.

All 32 timed paths matched across 45,044 samples. Cyan entered the deck first 63 times and Amber 65 times. There were 124 contacts before entry and four after. No opening lasted just one tick.

All 256 centre rays stayed blocked at spawn. The occupied sweep matched on 181,376 shots with 3,024 damaging hits and zero interceptions per build. Uniform rosters tested 128 directed pairs, 109 aim offsets and four stance combinations. The mixed and isolated tests used six archived pairs and two additional pairs that had hits in the uniform sweep. Only Cyan 2 against Amber 2, Amber 2 against Cyan 2 and Cyan 8 against Amber 1 did damage.

All four 90-second rooms per build recorded three device users. Bot impacts against other bots varied from 20 to 18 in each Gun Game sample and from 15 to 16 in each Classic sample. These live rooms used independent clocks. Identical shot inputs reproduced the same results.

Copper cups, Trough overflow and Propagation bench passed on keyboard and touch with resume, reload and replay. Twin gauges and Roof vent passed with postcards, scenic returns and direct exits at 320 and 1120 px. On the 320 px phone both preview heights increased from 149 pixels, reaching 175 at Twin gauges and 162 at Roof vent. Both kept a 288 pixel width at either zoom.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/plimsoll_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7288, 7289 and 7296.

```powershell
python -B game/qa/plimsoll_checks.py .local-check/ripcord-live .local-check/plimsoll-crown-live .local-check/plimsoll-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/ripcord-live .local-check/plimsoll-crown-live
```

If the optional sibling publication `.local-check/plimsoll-live` is present, the driver checks the final package against that first preview as well. The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `explore` suite captures 20 Cloudbell and ten manual Cinder views. The `local` suite includes the outpost controls and the paired route and shot checks. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.
