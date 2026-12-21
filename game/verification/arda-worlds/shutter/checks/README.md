# Shutter · Kestrel Cableway and 24 worlds

The [paired results](regression.json) compare [Plimsoll](../../plimsoll/checks/regression.json) with Shutter. Only Kestrel Cableway changed revision, from `da2bbab8124b` to `269c8df579a0`. All 24 layouts matched after removing the revision. The server files have different hashes. A separate comparison matched all 3,987 method signatures and bodies with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

Of 3,097 web assets, only `lantern.js`, `frontline-tour.js`, the atlas `views.js`, `yard.css`, their compressed copies and the current Field radio and Rescue gondola pictures changed. The other 142 atlas images matched. The radio clue matches in the tour and the atlas. The published tour modules matched on all crew, cover and machine positions and the 29 Kestrel story views, including all eight replies.

Only `frontline-salvage` changed among 814 meshes. All 612 original faces remain, and all 966 placements matched. The two badges add 36 outward faces per side. They cover the same rectangle between the straps and face the same way from opposite approaches. Their depth runs from 491 to 501 mm from centre. The vertex count rose from 1,368 to 1,670.

## Occupied views

The two radio faces are easiest to see from the centred approaches at z = −16.18. The usual 1× Rescue gondola camera sees the badge. Its 2× view crops the badge off the side of the frame, whether standing or using the automatic crouched view. Field radio retains the art at both zooms.

| Camera | Zoom | Changed WebGL pixels while empty | With actor | Changed Canvas pixels while empty | With actor |
|---|---:|---:|---:|---:|---:|
| Rescue gondola | 1× | 3,086 | 3,086 | 3,034 | 3,034 |
| Rescue gondola crouched | 2× | 0 | 0 | 0 | 0 |
| Field radio | 1× | 1,070 | 1,057 | 975 | 971 |
| Field radio | 2× | 4,036 | 4,002 | 4,004 | 3,959 |
| Centred west | 2× | 11,242 | 0 | 10,849 | 0 |
| Centred east | 2× | 11,251 | 0 | 10,852 | 0 |
| Through the parked carrier window | Both | 0 | 0 | 0 | 0 |

Only the 1× crew frame changed across the 144 station captures. All 720 actor masks, 720 depth controls and 48 colour frames per renderer matched. The additional 32 views used 480 × 270 WebGL and Canvas frames with a Cyan Fitter. Both standing and crouching masks matched at three detail levels. Every changed occupied pixel lay inside the changed background. All WebGL changes on the silhouette boundary had partial coverage.

The Fitter walked 1.7 m from the radio approaches and Return flash, 2 m from Rescue watch, 1.6 m on the raised carrier deck and 1.2 m outside the carrier. The through-window camera stood at (28.1, 0.24, 14.2), facing a player walking east to (25.2, 0, 14.2). We used ordinary eye height for the Rescue watch and Return flash ground controls. The native horizon checks cover the raised views of both cable car windows.

The first baseline capture differed in six Breakwater colours. Two fresh captures reproduced the archived Plimsoll values. The initial Shutter run also varied on the last seven colour pairs, starting partway through the 2× crouched Rescue gondola frame. The actor and depth masks remained identical. We repeated 16 camera pairs on each build twice in fresh browsers. Both repeats matched each other and reproduced the original Plimsoll frames. The report keeps the initial colour hashes under `stations.repeat` and each affected view’s `initial` field. The cause of these first-run differences is unresolved.

## Movement and combat

Both teams reached nine cover positions. The tested start clearances were at least 2.603 m for Cyan and 6.227 m for Amber. The native checks matched on 128 routes, 32 crossings, 12 room visits, 40 sight checks, 20 horizon checks and 50 patrol legs. All 192 door returns finished within 2 mm. All 80 fixed visits and 16 pursuits finished without wall contact. Of 92,160 moving sight checks, 33,006 stayed clear and none changed.

The [arrival replay](../../../../qa/KestrelArrivals/README.md) matched all 32 timed paths across 18,472 samples. Cyan entered the deck first 56 times and Amber 72 times. There were 221 sight windows in each direction. Cyan 7 and Amber 6 saw each other on tick seven in both deck assignments. The paired replay includes the stationary controls through tick 60.

All 256 centre rays stayed blocked at spawn. Two occupied sweeps matched on 245,904 shots, 2,184 damaging hits and zero interceptions per build. The [standard Kestrel sweep](../../../../qa/BotNavigationChecks/KestrelRoomDamage.cs) accounts for 55,808 shots. Amber 6 hit Cyan 7 in 120 cases, and Cyan 7 hit Amber 6 in 48. The second sweep repeats the uniform Fitter test and adds Wayfinders, mixed models and isolated pairs. The totals include the repeated control. Only the same two seats exchanged hits.

Each 90-second room recorded three device users. Bot impacts against other bots varied from 17 and 19 to 10 and 19 in Gun Game, and from 17 and 16 to 12 and 12 in Classic. Live rooms used independent clocks. Identical shot inputs reproduced the same outcomes.

Carrier window, Dispatch doorway and Valley station model passed with keyboard and touch, including resume, reload and replay. The player stood at 0.24 m on the carrier, then returned to ground level. Rescue watch and Return flash passed at 320 and 1120 px with postcards, scenic return and direct exits. Both phone previews retained 288 × 159 pixels at both zooms.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/shutter_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7288, 7289 and 7296.

```powershell
python -B game/qa/shutter_checks.py .local-check/plimsoll-crown-live .local-check/shutter-live .local-check/shutter-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/plimsoll-crown-live .local-check/shutter-live
```

The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `explore` suite captures 32 occupied Kestrel views plus the targeted repeats. The `local` suite includes the outpost controls and the paired route and shot checks. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.
