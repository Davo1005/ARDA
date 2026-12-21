# Potsherd · Reedline Conservatory and 24 worlds

The [results](regression.json) compare the [fitted Waxmark release](../../waxmark/fit/verification.json) with the Potsherd art preview. The driver checks the fitted server and client hashes, including the revised stylesheet. It verifies each Frostwheel schedule against the [Waxmark archive](../../waxmark/checks/regression.json) after accounting for the server identity in that file.

All 24 served layouts matched after removing the revision. Only Reedline Conservatory changed revision, from `8775ce0b01b7` to `0654c4a38414`. The assemblies have different hashes. A separate comparison matched 3,987 method signatures and bodies, with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

Only `power.js`, its two compressed copies and the current Reed cuttings image changed among 3,097 client assets. The other 143 atlas files matched. Of 814 meshes, only `reed-bed` changed, from 122 to 170 faces and 568 to 844 vertices. All 966 placements matched.

The [final release](../final.json) adds the Reeds control placement. The server hash, all 24 revisions and 1,236 of 1,237 uncompressed assets matched the art preview. Only `client.js` changed. The [five screen comparisons](../layout/README.md) isolate that change. The [public tour](../story/README.md) compares fitted Waxmark directly to the corrected client. For an exact rerun of the preview, use the fitted Waxmark client.js in a temporary copy of this release before publishing.

## Visibility

Only Reed cuttings changed at both zooms in the confirmed 144 station frames. The first candidate run also produced different hashes for six Breakwater backgrounds. Two complete repeats on the same build matched one another and restored those six baseline hashes. The initial hashes remain in `stations.repeat`. The cause of that transient difference is unknown. All 720 actor masks, 720 clear depth controls and 48 colour frames per renderer matched.

Starting at Reed cuttings and Nursery lamp, a Cyan Fitter advanced 1.5 and 3.1 m respectively. At 480 × 270, every occupied difference came from changed background pixels. No character pixel changed. Standing and crouched depth masks matched at three detail levels.

| View | Renderer | Target pixels | Changes while empty | Changes beside the target |
|---|---|---:|---:|---:|
| Reed cuttings | WebGL | 21,494 | 502 | 340 |
| Reed cuttings | Canvas | 21,198 | 363 | 219 |
| Nursery lamp | WebGL | 7,347 | 85 | 56 |
| Nursery lamp | Canvas | 7,141 | 38 | 24 |

## Stories and walking

Save a bloom retained all 44 visits on touch at 320 px and keyboard at 1120 px, including both retries, rewind and manual zoom. Guide moth retained 156 choices and camera states across six runs. Each width used reduced motion on WebGL and Canvas plus motion on WebGL. All three First pollen downloads matched the game frame in their own run. The report compares controls and cameras across builds and records separate photo hashes for the changed artwork.

Nursery lamp and Broken feed passed on both widths, including one metre of travel, postcards, scenic return and direct exits. The walk through Hide shutters, Garden gate and Unfinished mat passed resume, reload and restart.

## Movement and combat

Both teams reached four cover positions, both ramps and the ground bypass. Minimum start clearance from the tested cover was 2.3 m for Cyan and 4.899 m for Amber. The four team and stance circuits matched on 168 routes, 24 crossings, 20 room visits, 144 sight checks and 80 panel sight checks. The 288 door and 96 shelter returns finished within 2 mm. The 106 patrol legs matched. All 112 fixed visits and 16 pursuits finished without wall contact.

Of 92,160 moving sight checks, 14,286 stayed clear and none changed. First sight and both first hits coincided on the interior lane at ticks 269 standing and 518 crouched, and on the exterior lane at ticks 104 and 199. The 32 timed paths matched over 34,968 samples. Cyan entered first in 62 of 128 races and Amber in 66. All 128 contacts preceded deck entry, including four openings lasting one tick.

All 256 spawn centre rays remained blocked. The [occupied room sweep](../../../../qa/BotNavigationChecks/ReedlineRoomDamage.cs) reproduced 704 damaging shots among 129,056 accepted shots per build. Each uniform roster tested 128 directed pairs at 109 angles and four stance combinations. With either Wayfinders or Fitters, Amber 7 and 8 hit Cyan 8 in 96 and 80 cases, Cyan 1 hit Amber 7 in 52, and Cyan 8 hit Amber 8 in 124. These angles predate Potsherd. No bystander intercepted a shot. Tests of Cyan 4 against Amber 8 and Amber 7 against Cyan 6 in both directions found no damage in mixed or isolated pairs.

Each of four 90-second live rooms per build recorded two device users. Gun Game bot impacts varied from 16 and 16 to 14 and 15. Classic varied from 16 and 16 to 14 and 14. These observations used independent clocks and different snapshot counts. The controlled sweep above used identical inputs.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/potsherd_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7276, 7277, 7288, 7289 and 7296.

```powershell
python -B game/qa/potsherd_checks.py .local-check/waxmark-fit-live .local-check/potsherd-live .local-check/potsherd-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/waxmark-fit-live .local-check/potsherd-live
```

The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `explore` suite captures both occupied views and Guide moth. The `local` suite includes Save a bloom and the paired route and shot checks. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.
