# Stitchrail · Cinder Library and 24-world comparison

[The report](regression.json) compares [Boundleaf](../../boundleaf/checks/README.md) with Stitchrail. Only Cinder Library changed revision, from `33336ba5c428` to `f2d22f9c27f9`. All 24 arena responses matched after the driver removed the revision field.

## Marbling rack

The west rack has a herringbone seam and moth panels on its ends. Flat inlays replace small blocks on the existing oak trim and clasps. The marbling mesh gained 320 vertices and lost 94 source faces. Chrome assembled all 24 decorated sectors. Only `cinder-endpaper-marbling` changed among 814 meshes. The 966 placements and all materials matched.

| Source geometry | Boundleaf | Stitchrail |
|---|---:|---:|
| Marbling faces | 16,300 | 16,206 |
| Marbling vertices | 19,762 | 20,082 |
| Library faces | 25,516 | 25,422 |
| Library vertices | 43,988 | 44,308 |
| Faces across 24 worlds | 663,457 | 663,363 |

The gzip and Brotli copies of `marbling.js` expanded to their matching source. The only other change among 3,097 web files was the Cinder Library machine photograph, `10-machine-now.webp`. The other 143 atlas photographs matched. The test fetched the module and six Cinder Library photographs from both private servers.

## Index fault camera

Only the first machine view and its two colour frames changed in each renderer. At 480 × 270, we subtracted the empty and occupied images of a crouching Cyan Wayfinder in slot 19. The changed background pixels were identical with and without the actor. None intersected the actor contribution.

| Renderer | Changed background pixels | Actor pixels | Overlap |
|---|---:|---:|---:|
| WebGL | 285 | 11,516 | 0 |
| Canvas | 178 | 11,334 | 0 |

## Cinder Library

Both teams could reach the five cover positions, ramps and ground bypass. Standing and crouching players had no clear centre lines or direct hits across 256 directed spawn checks. None of the 112 fixed visits or 16 pursuits touched a wall. Of 92,160 moving sight checks, 51,112 were clear and none changed.

| Matched check | Result |
|---|---|
| Four team and stance circuits | 128 routes, 24 crossings, 16 room visits and 40 sight checks |
| Door returns and patrols | 128 returns within 2 mm, 17 turns per team |
| Deck approaches | 32 paths, 21,232 positions and 128 races |
| First deck entries | 65 Cyan, 62 Amber and one tie |
| Median times | First sight at 1.808 seconds, first deck entry at 6.2 seconds |

Cyan had multiple sight windows in 95 races. Four opening glimpses lasted a single tick. Holding the first arrival still left those windows unchanged.

Each build ran two Classic and two Gun Game rooms with one stationary host and three bots for 90 seconds. All three bots used devices in every room. Each of the eight rooms recorded seven hits between bots. Live counts depend on timing. The test counts unique opposing hits in playing states. A winning hit that appears only in the final state can be absent.

Key walk passed on keyboard and touch. Both runs visited Empty slot, Paper moth, Diamond key and Starling. We checked resume from the journal, saved checkpoints, reload and replay. Live stopping positions are recorded separately.

## All 24 worlds

| Matched check | Result per build |
|---|---|
| Access | 384 starts, 150 cover positions, 96 deck rays and 31 active rooms |
| Fixed visits | 2,368 arrivals in 1,963,292 updates with zero wall contacts |
| Pursuits | 384 arrivals, six existing contacts and no empty plans |
| Opening races | 3,072 outcomes |
| Moving sight | 276,480 positions and 2,211,840 checks with 596,852 clear |
| Guided walks | 22 walks, 76 stops, 9,002 matching frames and 98 saved states |
| Travel | 286 paths, 196,788 matching frames and 24 story returns |
| Station cameras | 143 of 144 backgrounds and 46 of 48 colour frames per renderer matched. All 720 actor masks and 720 depth controls matched |
| Renderer | 480 fixed views, 139,152 floor checks and 48 lighting headings |

Chrome started with ambience and footsteps off. It restored saved choices after reload. We checked footsteps alone, silent turns, mute, hiding the tab and closing the waiting room preview.

The 160 Spindle Quay loft visits and 38,720 Frostwheel schedules matched without contact. Salt Archive retained its six timing traces and 256 shelf orders, including the existing cabinet contact on step 47.

## Repeat

Use .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+ from the repository root. Keep the publications inside the checkout for access to the route fixtures. The driver uses isolated databases and ports 7268, 7269, 7271, 7274, 7275, 7277, 7279, 7288 and 7289.

```powershell
python -B game/qa/stitchrail_checks.py .local-check/boundleaf-live .local-check/stitchrail-live .local-check/stitchrail-repeat
```

The [driver](../../../../qa/stitchrail_checks.py) uses the [Airwave suite](../../../../qa/airwave_checks.py) and [Boundleaf comparison](../../../../qa/boundleaf_checks.py). To split the run, use `--stage before` followed by `--stage after`. The report lands in `verified/regression.json` under scratch. Repeat pixel checks using the same browser and renderer.
