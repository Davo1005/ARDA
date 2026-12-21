# Pinroll · Resonance and 24 worlds

The [paired results](regression.json) compare [Waystitch](../../waystitch/checks/regression.json) with Pinroll. Only Resonance changed revision, from `9f927a0e5271` to `92003f525f87`. All 24 served layouts matched. Of 3,097 web files, only `downbeat.js`, `yard.css`, their compressed copies and the current Five beats photo changed. A separate comparison matched 3,987 server method bodies with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

## Radio case

Only `frontline-salvage` changed across 814 meshes. All 660 faces outside the two barrels matched. Each barrel grew from 40 to 73 polygons. The five pin centres still sit 748.715, 835.448, 785.235, 878.815 and 757.845 mm above the base. All triangles face outward. No flat patches of different colours overlap at equal depth. Every barrel point remains at least 66.027 mm inside the collision boundary.

Only the nine crank faces differ between sides after reflection. On the reverse the raised plaque covered the old red grip by 44.709 mm in frontal projection. The upright red grip now clears the edge by 20.979 mm and the lip by 0.987 mm. This is horizontal clearance viewed straight on.

## Occupied views

Five beats accounts for both changed station frames out of 144 and one changed atlas photo out of 144. The 720 actor masks and depth controls matched. Another 52 camera comparisons at 480 × 270 included both faces, crouching, oblique approaches, both zoom levels, the story height and the opposite controls. A Cyan Fitter stood or crouched 1.2 m from the camera at three levels of detail.

| Changed pixels, empty / occupied | WebGL | Canvas |
|---|---|---|
| Five beats 1× | 857 / 454 | 598 / 318 |
| Five beats 2× | 676 / 0 | 590 / 0 |
| Field radio 1× | 306 / 26 | 193 / 15 |
| Field radio 2× | 1,013 / 82 | 784 / 69 |
| Front at story height 2× | 3,476 / 0 | 3,092 / 0 |
| Reverse at story height 2× | 3,871 / 0 | 3,520 / 0 |

The standing actor hid all changed paint at the two story-height cameras. Every occupied pixel difference was also present in the empty view. All silhouettes matched and WebGL changes touching the actor were confined to partially covered pixels.

## Access and combat

Both teams reached cover and crossed the 1.1 m deck. Minimum cover clearance across the eight starts per team was 1.625 m for each side. Four team and stance circuits covered 104 routes, 20 room visits, 16 crossings and 24 camera returns. The largest camera return error was 2 mm. All 22 patrol turns used a single plan. The 112 fixed visits had zero wall contacts. All 16 pursuits arrived with the existing single contact on Amber slot 4.

The two builds matched over 15,594 positions on 32 opening paths. Amber reached the deck first 65 times and Cyan 63. All 128 first contacts and 32 deck timings matched. Eight paired walks on the first seats retained cover in both directions at the start. Eight shelter trials reached cover. Moving sight retained 44,438 clear samples among 92,160.

The occupied and isolated sweep retained 792 damaging shots across 129,056 attempts. Every hit reached the intended target. A further 7,808 moving shots covered duels, occupied runs and individual bystander omissions. Both the duel and the occupied runs had 380 intended hits among 488 attempts. Single omissions retained 5,320 hits among 6,832 attempts.

Two independent 90-second rooms per mode recorded two device users in every run. Classic and Gun Game each recorded five bot impacts per room before and fifteen after. The free-running rooms sampled 327 snapshots before and 633 after. Their individual tick schedules were not recorded. We also crossed both assemblies and content trees at eight controlled schedules per mode. All 64 runs matched their counterparts at the same schedule, including the complete event histories. Counts varied from five to sixteen bot impacts across schedules.

## Rehearsal walk and tune

Keyboard and touch completed Tiled gate, Band’s chairs and Music stand. Both saved walks resumed from the first stop. Radio lane and Centre strip retained their postcards, returns and exits at widths 320 and 1,120. All 35 story visits per device kept their clues, choices and camera poses.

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

Use Python 3.10+ with assertions, Chrome, Playwright, Pillow, Node 22+ and .NET 10. Run the [driver](../../../../qa/pinroll_checks.py) from the checkout root with two local publications. The browser runs use isolated data on ports 7256–7259, 7268–7269, 7271 and 7288–7289.

```powershell
python -B game/qa/pinroll_checks.py .local-check/waystitch-final-live .local-check/pinroll-live .local-check/pinroll-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/waystitch-final-live .local-check/pinroll-live
```

For split runs, supply `--stage before` and then `--stage after`. The local suite requires the native bot fixture. It includes both story inputs, the public walk, both panels and the arrival and shot tests. The `explore` suite renders both radio faces and the comparison poses. The Downbeat transcripts here came from the parallel public story run. The local suite can reproduce them independently. Use `--suite verify` to write the paired report to `verified/regression.json` inside scratch. Keep Chrome version and renderer consistent for pixel comparisons.
