# Brineglass · Breakwater and 24-world comparison

[The results](regression.json) compare [Daypost](../../daypost/checks/README.md) with Brineglass. Breakwater alone changed revision, from `c59f28eca68e` to `e85d85b0c7cf`. All 24 served arenas matched after excluding that field.

## Pump pressure gauge

Only `drawdown.js`, its gzip and Brotli copies, and two of the 144 atlas photographs changed. Each server returned the expected script and six Breakwater photos. Both compressed copies expanded to the matching script. The updated photographs show Water tug and Water point.

Chrome assembled 814 meshes across 24 worlds. Only Breakwater’s `frontline-salvage` mesh changed. The two sides of the pump gained a total of 54 faces and 240 vertices. All 966 placements and all material lists matched.

| Geometry | Daypost | Brineglass |
|---|---:|---:|
| Pump mesh faces | 646 | 700 |
| Pump mesh vertices | 2,000 | 2,240 |
| Sector faces | 19,063 | 19,117 |
| Sector vertices | 56,400 | 56,640 |
| All faces | 663,487 | 663,541 |

## Visibility at the pump

The ordinary Water tug view was the only changed background among 144 station captures. All 48 standard colour frames per renderer matched, as did 720 actor masks and 720 depth controls.

We also walked forward for 21 ticks from both Water tug and Water point, then placed the Cyan Fitter with slot 18 at the resulting position 2.1 m away. Both standing and crouching depth masks matched at three detail settings. At 480 × 270 the standing actor covered the same pixels in each build.

| Camera and renderer | Actor pixels | Changed pixels without actor | Changed pixels with actor | Changes hidden by actor |
|---|---:|---:|---:|---:|
| Water tug, WebGL | 13,461 | 404 | 404 | 0 |
| Water tug, Canvas | 13,225 | 320 | 320 | 0 |
| Water point, WebGL | 14,804 | 69 | 55 | 14 |
| Water point, Canvas | 14,545 | 48 | 38 | 10 |

Three changed Water point pixels in WebGL touched the silhouette at x 282 and y 132–134. The next pixel to the right was clear on all three rows. No changes reached the interior of the silhouette or appeared outside the changed background.

## Tour and walk

The 60 Explore frames cover 15 actions at two magnifications on 360 × 740 touch and 1920 × 1200 desktop. The renderer sampled 1,250 ms with reduced motion. All actions, stages, positions, zoom states and returns matched. Twelve frames changed across Water tug and Battery feed. The Raise flag delivery views matched at both magnifications on both screens.

[A second replay](../../../../qa/brineglass_checks_battery.py) matched every tour frame to its original hash. From Battery feed the distant gauge is small. The following counts include every changed pixel in that camera. On the phone, the Tank glass signal leaves less height for the scene and clips part of the magnified gauge.

| Action | Phone 1× | Phone 2× | Desktop 1× | Desktop 2× |
|---|---:|---:|---:|---:|
| Battery feed | 13 | 31 | 108 | 0 |
| Tank glass | 13 | 13 | 108 | 0 |

Torn net, North gangway and Tide staff passed on foot with keyboard and touch, including resume, reload and restart. Transfer hose and Battery feed passed at 320 and 1120 px with matching viewpoints, travel and postcards. Both direct exits and scenic returns worked.

## Breakwater gameplay

All 16 starts retained access to 12 cover positions, both ramps and the ground bypass. The minimum clearances to the checked cover were 1.728 m for Cyan and 1.940 m for Amber.

| Check | Result per build |
|---|---|
| Team and stance circuits | 120 routes, 16 crossings, eight room visits and 48 sight tests |
| Patrols | 21 turns per team and maximum spawn error of 2 mm |
| Shelter and motion | Eight shelter walks and eight paired motion traces |
| Bot travel | 64 fixed arrivals and 16 pursuits without contact |
| Deck races | 63 first entries per team and two ties |
| Moving sight | 40,040 clear out of 92,160 with no positions or outcomes changed |
| Room fire | 120,336 accepted shots, 2,040 damaging, identical results |

Each build ran two Classic and two Gun Game rooms for 90 seconds with one stationary host and three bots. All three bots used devices in each sample. Observed impacts between bots were eight per Classic sample in both builds. Gun Game counts rose from eight to nine per sample. These live samples used independent clocks. [A comparison of the server methods](../../../../qa/daypost_checks_methods.cs) matched all 3,987 compiled bodies and their signatures.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow, NumPy and Python 3.10+. Keep publications inside the checkout for route fixtures. The [driver](../../../../qa/brineglass_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7276, 7277, 7288 and 7289.

```powershell
python -B game/qa/brineglass_checks.py .local-check/daypost-live .local-check/brineglass-live .local-check/brineglass-repeat
python -B game/qa/brineglass_checks_battery.py .local-check/daypost-live .local-check/brineglass-live .local-check/brineglass-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/daypost-live .local-check/brineglass-live
```

The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. Use `--suite verify` to write `verified/regression.json` under scratch. The second command replays the tour and checks the pixel counts and bounds. With the captured PNGs still in scratch, use `--verify-only` on the second command to repeat the pixel comparison offline.
