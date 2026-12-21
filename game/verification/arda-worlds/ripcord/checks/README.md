# Ripcord · Saffron Tideworks and 24 worlds

The [paired results](regression.json) compare [Hemline](../../hemline/checks/regression.json) with Ripcord. Only Saffron Tideworks changed revision, from `13791b477d35` to `f34f8c5a38ff`. The other 23 revisions, including Cinder Library, matched. All 24 served layouts matched after removing the revision. The server files have different hashes. A separate comparison matched all 3,987 method signatures and bodies with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

Of 3,097 web assets, only `vane.js`, `client.js`, `frontline-tour.js`, `yard.css`, their compressed copies and the current Aid station and Clinic case atlas pictures changed. The other 142 atlas images matched. Only `saffron-case` changed among 814 meshes. All 72 original faces remain. Both sides gained 22 faces each and the vertex count rose from 288 to 464. No addition intersects either gap between parcels at local heights 0.683–0.695 and 0.799–0.811. All 966 placements matched.

## Occupied views

The crew view changed at 1× and 2×. Two further complete captures matched each other after a first run varied in Parallax colour. Those repeats matched the original Parallax capture. The report retains the initial hashes under `stations.repeat`. We could not establish why the first colours varied. All 720 actor masks, 720 depth controls and 48 colour frames per renderer matched. The ten manual Cinder views matched Hemline byte for byte at the original, turned, step back and crossing poses. The automatic story camera is covered separately.

We walked a Cyan Fitter toward the case for 1.7 m from Clinic case and each centred view, 2.5 m from Aid station and 3.7 m from Open latch. Two more tests approached the opposite side at x = 1.2 m. Each 480 × 270 frame was rendered with and without the actor.

| Bearing at 2× | Changed WebGL pixels while empty | With actor |
|---|---:|---:|
| Clinic case | 2,512 | 2,512 |
| Aid station | 530 | 347 |
| Centred south | 2,365 | 0 |
| Centred north | 2,370 | 2 |

All 14 silhouettes matched in WebGL and Canvas. Standing and crouching masks matched at three detail levels. All changed colours occurred within the new paint. All 53 WebGL samples overlapping a silhouette had partial coverage, with alpha 64, 128 or 191. All 15 Canvas overlaps touched the silhouette boundary. Behind the case the standing target kept 54 and 55 pixels at 1× and 211 pixels each at 2×. The crouching target stayed hidden there.

## Movement and combat

Both teams reached six cover positions. Tested start clearances measured at least 3.218 m for Cyan and 5.572 m for Amber. On the gauge hall and quay bypass controls, first sight and hits in both directions occurred at tick 23 while standing and 36 while crouched. The native checks matched on 88 routes, 32 crossings, 16 room visits, 200 sight checks and 82 patrol legs. All 128 door and 96 shelter returns finished within 2 mm. All 96 fixed visits and 16 pursuits finished without wall contact. Of 92,160 moving sight checks, 14,338 stayed clear and none changed.

The 32 timed paths matched across 30,438 samples. Cyan entered the deck first 60 times and Amber 68 times. All 128 contacts came before entry. Two openings lasted just one tick.

All 256 centre rays stayed blocked at spawn. The 26,184 focal and sweep shots reproduced 336 damaging hits and zero centre hits. A denser occupied sweep repeated 137,776 shots with 2,504 damaging hits. Uniform rosters used all 128 directed pairs, 109 angles and four stance combinations. We also tested Amber 6 against Cyan 7 and Amber 3 against Cyan 5 and 7 in both directions under mixed and isolated conditions. Only Amber 3 hit Cyan 5 in those tests. No bystander intercepted a shot.

Each of the four 90-second rooms per build recorded three device users. Bot impacts against other bots varied from 14 and 18 to 6 and 16 in Gun Game and from 10 and 10 to 6 and 6 in Classic. The live clocks ran independently. The two controlled sweeps matched exactly.

Pan bridge, Grading screens, Salt trays and Tide gauge passed with keyboard and touch, including resume, reload and replay. Open latch and Missing vane passed at 320 and 1120 px with postcards, scenic return and direct exits.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/ripcord_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7288, 7289 and 7296.

```powershell
python -B game/qa/ripcord_checks.py .local-check/hemline-final-live .local-check/ripcord-live .local-check/ripcord-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/hemline-final-live .local-check/ripcord-live
```

The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `explore` suite captures 14 Saffron and ten manual Cinder views. The `local` suite includes the outpost controls and the paired route and shot checks. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.
