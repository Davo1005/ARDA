# Quilltip · Coil Market and 24-world checks

The [paired results](regression.json) compare Sealcut with Quilltip. Only Coil Market changed revision, from `912298f641dc` to `edff7fba508b`. All 24 published arena definitions matched once the revision label was read separately.

## The repair wall

The ink V on the courier's wax seal now narrows to a lower point. Each half has one additional vertex, adding two triangles in total. Measured in fractions of the envelope width, the shoulder corners sit 0.014 above the envelope's centre line and the tip sits 0.206 below it. The assembled repair wall still contains 260 source faces. Its mesh, `goldfold-shelter`, was the only changed mesh. The full Coil Market retained 45 meshes, 61,542 source faces and 44 placements. The combined count across all 24 sectors stayed at 814 meshes, 662,447 source faces and 966 placements.

Only `assets/worlds/tokyo/shelter.js` and its gzip and Brotli copies differed among the 3,097 web files. The compressed copies expanded to their respective scripts. All 144 atlas photographs matched. The driver fetched the script and the six Coil Market photographs from each private server.

The fixed station cameras kept all 144 background hashes. Both renderers retained 48 colour frames each. All 720 actor masks and 720 depth controls matched. These cameras check ordinary sector play. The courier's seal is examined at closer range in the separate artwork study.

## Across Coil Market

| Check | Matched result per build |
|---|---|
| Teams | Both teams reached nine cover positions, both ramps and the ground bypass |
| Bots | 160 fixed visits and 16 pursuits without contact |
| Sight | 40,476 of 92,160 moving checks clear and zero changed positions |
| Starts | 256 directed checks across both stances with no clear centre line or direct hit |
| Shelter | 16 shelter walks and 16 paired motion tests |
| Circuit | 240 routes, 32 room visits and 16 crossings across four team and stance combinations |
| Returns | 416 door returns and 320 checks of the outpost approaches |
| Patrols | 13 turns for each team and 160 courier legs |

The four walkers went through both workshop entrances, followed the two-way market routes and returned within 2 mm of their starting positions.

**Deck access.** The driver compared all 23,746 positions on 32 approaches. Each team entered first 64 times in 128 races. Median first contact came at 2.758 seconds and median first entry at 7.683 seconds. Cyan had multiple sight windows in 79 races. Holding the first arrival on the deck changed Cyan's sight windows in the same 14 assignments on both builds.

**Rear lockers.** The [moving shot check](../../../../qa/CoilFoot/README.md) replayed the 31 recorded poses, a separate smoothed aim and two longer eastbound approaches. All 1,152 moving frames and 32 stationary controls matched. The recipients or misses stayed the same on 10,368 moving shots and 204 control shots.

**Live rooms.** Each build ran two Classic and two Gun Game rooms, observed for 90 seconds apiece. All three bots used devices in every room, and every room had hits between bots. The impact counts varied with live scheduling. The separate [Classic replay](rooms.md) holds the clock fixed across both server builds and both web directories.

## Explore

Market walk resumed and replayed through Fish counter, Indigo curtains and Soba kitchen. The Locker row and Sorting tray outposts restored the saved views after movement, returned from scenic mode and saved postcards. The live movement test stopped at slightly different positions across runs, up to 11 mm apart. Each return restored the position saved within that run.

The Carry mail test made 43 choices at 320 px and again at 1120 px. It tried both gate numbers, followed the V on the seal, retried the wrong locker, chose between the scanner and the winged slot, posted the letter and replayed the receipt. The camera and story records matched [Sealcut](../../sealcut/checks/README.md), including the reduced-motion run.

## All 24 worlds

| Test | Result per build |
|---|---|
| Starts and access | 384 starts, 150 cover positions, 96 deck rays and 31 active rooms |
| Fixed visits | 2,368 arrivals in 1,963,292 updates with zero wall contacts |
| Pursuits | 384 arrivals, six existing contacts and no empty plans |
| Races | 3,072 unchanged outcomes |
| Moving sight | 276,480 positions and 2,211,840 checks, 596,852 clear |
| Walks | 22 walks, 76 stops, 9,002 matched frames and 98 saved states |
| Travel | 286 paths, 196,788 matching frames and 24 story returns |
| Renderer | 480 fixed views, 139,152 floor checks and 48 lighting headings |

Ambience and footsteps started off in Chrome. Saved settings returned on reload. We checked footsteps alone, silent turns, mute, hiding the tab and closing the waiting room preview.

Spindle Quay retained 160 fixed loft visits. Frostwheel matched all 38,720 schedules without contact. Salt Archive retained its six timing traces and 256 shelf orders, including the existing cabinet contact on step 47.

## Repeat

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. The two publications belong under the checkout so the route fixtures can find their archives. Private HTTP servers use separate databases on 7268, 7269, 7271, 7274, 7275, 7277 and 7279.

```powershell
python -B game/qa/quilltip_checks.py .local-check/sealcut-live .local-check/quilltip-live .local-check/quilltip-repeat
```

The [driver](../../../../qa/quilltip_checks.py) accepts `--stage before` followed by `--stage after`. For a split run, start `--suite local` after `--suite native` has prepared its bot checker. The `approaches`, `browser`, `geometry`, `salt` and `intervals` suites run separately. Finish with `--suite verify` to write `verified/regression.json` under scratch. Use the same browser and renderer to repeat the archived pixel checks.
