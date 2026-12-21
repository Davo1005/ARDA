# Cobaltshift · Kiln Arcade and 24-world comparison

[The results](regression.json) compare [Brineglass](../../brineglass/checks/README.md) with Cobaltshift. Only Kiln Arcade changed revision, from `25201a3f3a69` to `246a3e7b0e74`. All 24 served arenas matched after excluding that field. [The method comparison](../../../../qa/daypost_checks_methods.cs) matched all 3,987 compiled server method bodies and their signatures.

## Aid station and Night furnaces

Among 3,097 web files the only changes were `foundry.js`, `frontline-tour.js`, their Brotli and gzip copies and the Night furnaces atlas photograph. The compressed files expanded to the correct scripts. Each server returned both scripts and the six expected Kiln photographs. The saved atlas kept 143 photographs unchanged.

The tour script changed one expression. The opening splint clue now takes its detail height of 0.31 m from a copy of the crew camera. The station checks below use the original fixed poses, independently of that story camera.

The cobalt and gold tags appear on both sides of the aid cabinet. Of 814 meshes assembled by Chrome, only `frontline-salvage` changed. The cabinet gained 18 faces and 96 vertices. Kiln Arcade now has 19,600 faces and 50,883 vertices. The 24 worlds contain 663,559 faces. All 966 placements and all material lists matched.

The ordinary Night furnaces background changed. The other 143 station frames and all 48 standard colour frames per renderer matched. All 720 actor masks and 720 depth controls matched.

## Occupied cameras

We walked forward for 15 ticks at Night furnaces and 21 at Aid station, placing a Cyan Fitter with slot 18 at 1.5 m and 2.1 m respectively. The first camera has less clearance. Standing and crouching masks matched at three detail settings for each camera. The standing actor occupied exactly the same pixels in each 480 × 270 comparison.

| Camera and renderer | Actor pixels | Changes without actor | Changes with actor | Hidden changes |
|---|---:|---:|---:|---:|
| Night furnaces, WebGL | 21,854 | 723 | 498 | 225 |
| Night furnaces, Canvas | 21,546 | 659 | 451 | 208 |
| Aid station, WebGL | 13,911 | 169 | 121 | 48 |
| Aid station, Canvas | 13,611 | 133 | 86 | 47 |

Sixteen changed WebGL pixels touched the top edge of the actor at Night furnaces. Each had a clear neighbour within one pixel. No changes reached the actor interior or appeared outside the changed background.

## Existing exposure at the starts

All 256 directed centre checks were blocked. A separate [occupied-room test](../../../../qa/BotNavigationChecks/OccupiedOpeningDamage.cs) fired 137,776 shots per build across 109 aim angles and four shooter and target stances. Both builds produced the same 760 damaging shots. Every hit was from Amber to Cyan and reached the intended opponent. This is an existing side imbalance in the tested angles.

| Shooter → target | Damaging angles of 109 per stance and uniform roster | Closest damaging chord offset |
|---|---:|---:|
| A1 → C8 | 3 | ±0.44999 m |
| A5 → C6 | 20 | −0.29 m |
| A6 → C7 | 37 | −0.15 m |
| A7 → C6 | 32 | +0.19 m |
| A8 → C8 | 3 | ±0.44999 m |

Both uniform rosters tested all 128 directed pairs. The three archived opening pairs C4/A3, C7/A7 and C8/A5 also ran in both directions with nine model combinations and with just the two players. None of those extra shots dealt damage. The test uses stationary starts with standing bystanders. The exact signed offsets in `kiln.circuits.openingPairs` separate the two aim calculations. Checking A6 → C7 first would cover the widest observed gap.

## Movement and rooms

Cyan and Amber retained access from all 16 starts to six cover positions, both ramps and the ground bypass. Minimum clearance to the checked cover was 2.425 m for Cyan and 1.486 m for Amber.

| Kiln check | Result per build |
|---|---|
| Team and stance circuits | 136 routes, 24 crossings, 16 room visits, 32 sight checks and eight signal checks |
| Door returns and patrols | 160 returns within 2 mm and 41 turns per team |
| Bot travel | 96 fixed arrivals and 16 pursuits without contact |
| Deck races | 62 first entries for Cyan and 66 for Amber |
| Moving sight | 14,096 clear out of 92,160 with no changes to positions or visibility |
| First contact | 39,569 samples on 32 paths, first sight before entry in 115 assignments and after in 13 |

Each publication ran two Classic and two Gun Game rooms for 90 seconds with a stationary host and three bots. Brineglass recorded 15 impacts between bots in both Classic samples, and 17 and 15 in Gun Game. Two or three bots used devices. All four Cobaltshift samples recorded 17 impacts and three device users. These observations use independent clocks. The paired shots above fix the starting positions and angles.

Stamped greenware, Fired glaze samples and Left mosaic workboard passed on foot with keyboard and touch. We checked the scenic detour, hiding and reopening the walk, resuming from the journal, reload and replay. Shift signal and Trolley splint passed at 320 and 1120 px with matching viewpoints, travel and postcards. Both direct exits and scenic returns worked.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/cobaltshift_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7288 and 7289.

```powershell
python -B game/qa/cobaltshift_checks.py .local-check/brineglass-live .local-check/cobaltshift-player .local-check/cobaltshift-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/brineglass-live .local-check/cobaltshift-player
```

The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `explore` suite captures the two occupied stations. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.
