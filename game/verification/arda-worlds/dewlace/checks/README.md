# Dewlace · Rain Gardens and 24-world comparison

[The results](regression.json) compare [Cobaltshift](../../cobaltshift/checks/README.md) with Dewlace on isolated servers. Only Rain Gardens changed revision, from `e3d1c373a371` to `ac789b7402dc`. All 24 arena definitions matched after excluding the revision field. [The server comparison](../../../../qa/daypost_checks_methods.cs) matched 3,987 compiled method bodies and their signatures.

## Seedlings

The front planter has 13 blades. Both faces of each blade now show tapered veins. Chrome assembled all 814 meshes across the 24 worlds. Only `frontline-salvage` changed. All 966 placements and all material lists matched.

| Geometry | Cobaltshift | Dewlace |
|---|---:|---:|
| Planter faces | 564 | 772 |
| Planter vertices | 1,630 | 1,890 |
| Rain Gardens faces | 10,845 | 11,053 |
| Rain Gardens vertices | 32,373 | 32,633 |
| Total faces | 663,559 | 663,767 |

Among 3,097 web files, only `rill.js`, its Brotli and gzip copies and the two atlas photographs of Rain leaf and Seed nursery changed. Both compressed copies expanded to their matching script. Each server returned the expected script and six Rain Gardens photographs. The other 142 photographs matched across the atlas.

## Visibility

Both Rain leaf magnifications changed. The other 142 station backgrounds and all 48 standard colour frames per renderer matched. All 720 actor masks and 720 depth controls matched.

We walked forward 21 ticks from Rain leaf and Seed nursery, then placed the Cyan Fitter with slot 18 at the resulting positions, 2.1 m from each camera. Both standing and crouching depth masks matched at three detail settings. The standing actor occupied the same pixels at 480 × 270 in both builds.

| Camera and renderer | Actor pixels | Changes without actor | Changes with actor | Hidden changes |
|---|---:|---:|---:|---:|
| Rain leaf, WebGL | 12,643 | 2,261 | 913 | 1,348 |
| Rain leaf, Canvas | 12,449 | 2,113 | 812 | 1,301 |
| Seed nursery, WebGL | 11,632 | 850 | 460 | 390 |
| Seed nursery, Canvas | 11,454 | 761 | 411 | 350 |

At Rain leaf, 31 changed pixels in WebGL touched the actor boundary. All were within one pixel of clear space. No changes reached the actor interior or appeared outside the changed background.

## Rain Gardens gameplay

Both teams reached six cover positions, both ramps and the ground bypass from all 16 starts. Minimum clearance to the checked cover was 3.682 m for Cyan and 3.183 m for Amber.

| Check | Result per build |
|---|---|
| Team and stance circuits | 112 routes, 24 crossings, 12 room visits, 176 sight tests and 16 gauge and tray checks |
| Door returns and patrols | 160 returns within 2 mm and 39 turns per team |
| Spawn protection | 256 directed centre checks, zero clear lines and zero direct hits |
| Bot travel | 80 fixed arrivals and 16 pursuits without contact |
| Deck races | 64 first entries per team and zero ties |
| Moving sight | 16,742 clear out of 92,160 with no position or outcome changes |
| First contact | 38,094 samples on 32 paths, first sight before deck entry in all 128 assignments |

The [room test](../../../../qa/BotNavigationChecks/RainRoomDamage.cs) covered 109 aim angles, all 128 opposing seat directions, four stance combinations and two uniform rosters. For Cyan 4 aiming at Amber 6 it also tested nine model pairs, removal of Amber 3 and an isolated pair. Both publications produced 116,412 accepted shots, including the same 1,608 damaging shots from offset angles. No bystander intercepted a shot. None of the three additional Cyan 4 to Amber 6 trials caused damage.

These existing openings matter even though the centre checks are clear of hits. The two uniform rosters each gave the following totals across all four stance combinations.

| Shooter → target | Damaging shots per uniform roster |
|---|---:|
| Amber 3 → Cyan 4 and Cyan 4 → Amber 3 | 124 each way |
| Amber 4 → Cyan 4 and Cyan 4 → Amber 4 | 212 each way |
| Amber 6 → Cyan 4 | 92 |
| Amber 7 → Cyan 6 | 40 |

Each build also ran two Classic and two Gun Game rooms for 90 seconds with a stationary host and three bots. All three bots used devices in every sample. Classic recorded 15 and 13 impacts between bots in both releases. Gun Game recorded 20 in each Cobaltshift sample and 15 in each Dewlace sample. These observations use independent clocks, so they cannot isolate a change in gameplay.

The seed packet cabinet and three marked flowers passed on keyboard and touch. We checked the detour, hiding and reopening the walk, resuming from the journal, reload and replay. Hidden tray and Rain gauge passed at 320 and 1120 px with matching viewpoints, travel and postcards. Both direct exits and scenic returns worked.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/dewlace_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7288 and 7289.

```powershell
python -B game/qa/dewlace_checks.py .local-check/cobaltshift-player .local-check/dewlace-live .local-check/dewlace-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/cobaltshift-player .local-check/dewlace-live
```

The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `explore` suite captures the two occupied stations. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.
