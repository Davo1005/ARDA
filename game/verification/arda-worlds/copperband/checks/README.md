# Copperband · Salt Archive and 24-world comparison

[The results](regression.json) compare [Dewlace](../../dewlace/checks/README.md) with Copperband on isolated servers. Salt Archive alone changed revision, from `3f70beb2b438` to `bc595f34ad73`. The 24 arena definitions matched after excluding that field. [The compiler check](../../../../qa/daypost_checks_methods.cs) matched all 3,987 compiled method bodies and their signatures.

## Field radio

The three dials on each side now have distinct needle angles. Chrome assembled 814 meshes. Only `archive-register-radio` changed. All 966 placements and the material lists matched.

| Geometry | Dewlace | Copperband |
|---|---:|---:|
| Radio faces | 156 | 186 |
| Radio vertices | 570 | 768 |
| Salt Archive faces | 14,359 | 14,389 |
| Salt Archive vertices | 33,666 | 33,864 |
| Total faces | 663,767 | 663,797 |

Only `ledger.js`, its gzip and Brotli copies, and the Salt peaks and Missing record photographs changed among 3,097 web files. The other 142 atlas photographs matched. The compressed copies expanded to the matching scripts. Both servers returned the expected script and six Salt Archive photographs each.

## Occupied cameras

Salt peaks changed at both magnifications. The ordinary Missing record view changed by a few pixels. The other 141 station backgrounds matched. Both Missing record colour frames changed in each renderer, leaving 46 of 48 matched per renderer. All 720 actor masks and 720 depth controls matched across the 24 worlds.

At Salt peaks, a full 21-tick forward approach reaches the cabinet. We used 16 ticks to place the standing Cyan Fitter 1.6 m ahead, clear of the cabinet. Field radio uses the full 21 ticks and 2.1 m. Missing record uses the standard crouching Amber Fitter. All captures use slot 18. Each actor occupied the same pixels in both builds at 480 × 270.

| Camera and renderer | Actor pixels | Changes without actor | Changes with actor | Hidden changes |
|---|---:|---:|---:|---:|
| Salt peaks, WebGL | 19,661 | 526 | 243 | 283 |
| Salt peaks, Canvas | 19,375 | 487 | 220 | 267 |
| Field radio, WebGL | 13,395 | 145 | 53 | 92 |
| Field radio, Canvas | 13,118 | 129 | 42 | 87 |
| Missing record, WebGL | 9,165 | 5 | 5 | 0 |
| Missing record, Canvas | 8,982 | 3 | 3 | 0 |

At Salt peaks and Field radio, three changed WebGL pixels per view touched the actor boundary. All were within one pixel of clear space. No change reached the actor interior or fell outside the changed background.

## Salt Archive gameplay

Cyan and Amber kept access from all 16 starts to nine cover positions, both ramps and the ground bypass. The minimum measured clearance to the checked cover was 1.615 m for Cyan and 1.650 m for Amber.

| Check | Result per build |
|---|---|
| Team and stance circuits | 104 routes, 24 crossings, 12 room visits, 208 sight tests and 28 closed cabinet approaches |
| Returns and patrols | 160 door returns within 2 mm, 96 shelter returns and 49 patrol turns per team |
| Spawn protection | 256 directed centre checks, zero clear lines and zero direct hits |
| Bot travel | 80 fixed arrivals and 16 pursuits without contact |
| Deck races | 59 first entries for Cyan, 68 for Amber and one tie |
| Moving sight | 34,860 clear out of 92,160 with no position or outcome changes |
| First contact | 23,366 samples on 32 paths, first sight before deck entry in all 128 assignments |

The [occupied room test](../../../../qa/BotNavigationChecks/SaltRoomDamage.cs) covered all 128 opposing seat directions, four stance combinations and 109 aim angles in two uniform rosters. Cyan 5 to Amber 8 and both directions between Cyan 8 and Amber 8 also ran in nine model combinations and in isolated pairs.

Both publications accepted 124,696 shots. The same 896 angled shots caused damage, 448 in each uniform roster. The counts below are per uniform roster across four stance combinations. No bystander intercepted a shot. No additional mixed or isolated trial caused damage.

| Shooter → target | Damaging shots |
|---|---:|
| Cyan 4 → Amber 2 | 176 |
| Cyan 7 → Amber 2 | 156 |
| Cyan 4 → Amber 3 | 56 |
| Amber 6 → Cyan 6 | 32 |
| Amber 3 → Cyan 4 | 28 |

The largest existing exposure affected Amber 2. These counts measure a fixed set of angles at the stationary starts. They do not estimate how often a player takes damage in a live room.

Each build ran two Classic and two Gun Game rooms for 90 seconds with a stationary host and three bots. All three bots used devices in every sample. Dewlace recorded 10 and 11 impacts between bots in Classic and 18 and 16 in Gun Game. Each Copperband sample recorded 13. Live observations use independent clocks. The controlled room test above fixes the starts and aim angles.

## Survey and saved walks

Keyboard and touch covered Salt peaks, Paper drawer, Dish reader, Missing record and Core Gallery. The walk passed resume, reload and restart. Paper drawer and Dish reader passed at 320 and 1120 px with postcards, scenic and direct returns and route exits.

The well tour matched 42 steps per width, including retries. Six survey runs covered 240 states across WebGL and Canvas, moving and reduced-motion views. The controls, camera records and six exact postcards matched the [previous controls](../../nightferry/checks/regression.json). Animated screenshots use live clocks, so the comparison checks their recorded hashes within each run.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/copperband_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7276, 7277, 7282, 7283, 7288 and 7289.

```powershell
python -B game/qa/copperband_checks.py .local-check/dewlace-live .local-check/copperband-final-live .local-check/copperband-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/dewlace-live .local-check/copperband-final-live
```

The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `actor` suite requires the `browser` records and captures the three occupied views. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.
