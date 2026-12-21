# Waxmark · Tideglass Works and 24 worlds

The [paired results](regression.json) compare [Copperband](../../copperband/checks/regression.json) with Waxmark. All 24 served layouts matched after removing the revision. Only Tideglass Works changed revision, from `ad038371e72a` to `f022f607eb2f`. The two server files have different hashes. A separate comparison matched all 3,987 method signatures and bodies.

Of 3,097 client assets only `flask.js`, its two compressed copies and the current Half gate and Water point atlas images changed. The other 142 atlas images matched. Only `tideglass-pump` changed among 814 meshes, from 178 to 232 faces and 804 to 1,020 vertices. All 966 placements matched.

## Visibility and the ferry

Half gate changed at both zooms in the 144 station captures. The other 142 frames, 720 actor masks, 720 clear depth controls and 48 colour frames per renderer matched.

For the two affected cameras we stepped forward 1.8 m at Half gate and 1.4 m at Water point to place a Cyan Fitter. We compared 480 × 270 frames with and without the standing character. Each occupied difference belonged to the changed background. No character pixel changed. Standing and crouched depth masks matched at three detail levels.

| Camera | Renderer | Target pixels | Background changes | Still visible beside target |
|---|---|---:|---:|---:|
| Half gate | WebGL | 16,395 | 135 | 91 |
| Half gate | Canvas | 16,122 | 89 | 54 |
| Water point | WebGL | 20,561 | 25 | 7 |
| Water point | Canvas | 20,317 | 7 | 2 |

At 360 × 740 on touch and 1920 × 1200 on keyboard we replayed 15 ferry stops at both zooms with reduced motion and a fixed render time. Only Send water and Find loop changed, eight of 60 frames. The remaining 52 matched, including delivery and replay. The checked seal appeared only after safe delivery. Sealed flasks and Half-raised gate also passed at 320 and 1120 px with saved viewpoints, one metre of travel, postcards and both exits. The four-stop walk retained resume, reload and restart.

## Movement and combat

Both teams reached cover, the ramps and the bypass. Minimum clearance from the tested cover was 3.666 m for Cyan and 2.425 m for Amber. All 16 starts, 88 routes, 32 crossings, 12 room visits, 136 sight checks, 82 bot legs, 96 door returns and eight view returns matched. Maximum door error was 2 mm. All 80 fixed visits and 16 pursuits finished without contact. Moving sight retained 34,974 clear checks out of 92,160.

In four approach tests the first sight tick equalled the first hit tick in both directions. Standing and crouched results were 264 and 506 in the hall, 112 and 214 on the east quay. The 32 timed paths matched over 27,054 samples. Cyan reached the deck first in 56 of 128 races and Amber in 72. The existing 1.625 s median gap includes 1.608 s before the climb.

All 256 spawn centre rays remained blocked. The [room damage check](../../../../qa/BotNavigationChecks/OccupiedOpeningDamage.cs) reproduced 424 damaging shots in 129,056 accepted shots per build. Each uniform roster tested 128 directed pairs at 109 aim offsets across four stances. With either Wayfinders or Fitters, Cyan 2 hit Amber 6 in 108 cases and Cyan 7 hit Amber 6 in 104. No bystander intercepted a shot. Extra tests of Cyan 4 against Amber 6 and Cyan 6 against Amber 4 in both directions found no damage with mixed models or isolated pairs. The two exposed angles and the deck timing gap predate this art change.

Each of four live rooms per build recorded three device users. Gun Game bot impacts varied from 13 and 13 to 12 and 11. Classic varied from 14 and 13 to 12 and 11. These rooms ran on independent clocks with different snapshot counts. The controlled shot comparison above used identical inputs.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/waxmark_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7276, 7277, 7288 and 7289.

```powershell
python -B game/qa/waxmark_checks.py .local-check/copperband-final-live .local-check/waxmark-live .local-check/waxmark-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/copperband-final-live .local-check/waxmark-live
```

The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `explore` suite captures both occupied views and the ferry tour. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.
