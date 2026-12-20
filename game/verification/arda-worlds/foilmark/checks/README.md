# Foilmark · gameplay and browser checks

The [paired report](regression.json) compares [Latchmark](../../latchmark/checks/README.md) and Foilmark. The 24 layout responses matched after removing their revision labels. The shared equipment module changed every revision. Among 3,097 web files only that module, its Salt Archive helper, their two compressed copies apiece and the current *Missing record* atlas image changed. All 143 other atlas images matched. Both Brotli and gzip copies expanded to the original scripts.

The driver assembled all 24 maps in Chrome using each publication’s arena loader, floor sampler and equipment pass. It compared meshes, material definitions and placements after removing the loopback origin from texture references. The 23 other maps matched across 785 meshes, 648,024 source faces and 937 placements. Within Salt Archive only `frontline-screen-5` changed from 676 to 728 faces. The other 28 meshes, materials and placements matched. The driver also checked the two served scripts and all six Salt Archive atlas images against their respective web directories.

## Salt Archive

Both teams reached all nine covers, both ramp approaches and the ground bypass. All 80 fixed visits and 16 pursuits finished without wall contact. In 128 opening races Cyan entered first 59 times and Amber 68 times, with one tie. The median was 2.275 s to first contact and 6.867 s to first deck entry. The same 34,860 of 92,160 moving sight samples were clear. Player positions matched.

Standing and crouching circuits at 60 Hz matched [Nightferry’s original routes and room results](../../nightferry/checks/regression.json). Each team visited all three rooms in each stance. Across the four circuits, the tests covered 104 routes, 24 crossings, 208 sight tests and 28 closed shoulders. Players returned within 2 mm of the starting point. All 16 seats in both stances supplied 160 door returns and 96 shelter returns. Each team’s patrol completed 49 legs.

The [256 shelf orders and six direct and return traces](../../undertow/checks/README.md) matched Latchmark. One known contact remains in the shelf orders. Amber 1 touched cabinet 19 on step 47, replanned on 121 and reached the shelf on 606. The six additional traces reproduced the same contact at step 16 at 20 Hz and step 47 at 60 Hz. These checks compare full routes and contact records independently of machine timings.

| Room replay | Accepted shots | Damaging shots | Intervening hits |
|---|---:|---:|---:|
| Wayfinder rooms | 55,808 | 448 | 0 |
| Fitter rooms | 55,808 | 448 | 0 |
| Mixed models at the drawer | 11,772 | 0 | 0 |
| Isolated pairs | 1,308 | 0 | 0 |

Both builds produced the same result for every shot. The uniform rooms retain the same 896 damaging shots. The mixed and isolated cases cover C5 to A8 and both directions between C8 and A8. Each publication also hosted two Classic rooms and two Gun Game rooms for 90 seconds each. Bots used their devices and hit one another in each room. Exact live counts vary with scheduling.

The keyboard and touch walks visited all five stops and resumed from saved progress and the journal. Paper drawer and Dish reader restored their camera positions and returned to the route. The fox and drawer sequence reproduced 42 visits at each width. The well survey repeated 240 states across six Canvas and WebGL runs including reduced motion. All six postcards reproduced the original pixels.

## All 24 maps

| Test | Result per build |
|---|---|
| Access | 384 starts, 150 cover positions, 96 deck rays and 31 active rooms |
| Bot movement | 2,368 arrivals over 1,963,292 updates without wall contact |
| Pursuits | 384 arrivals with the same six contacts and no empty plans |
| Openings | 3,072 matching race outcomes |
| Moving sight | 276,480 positions and 2,211,840 tests, 596,852 clear |
| Guided walks | 22 walks, 76 stops, 9,002 camera frames and 98 saved states |
| Routes | 286 paths, 196,788 matching frames and 24 story returns |
| Stations | 720 actor masks, 720 depth controls, 144 background frames and 48 colour frames per renderer |
| Rendering | 480 static views, 139,152 floor samples and 48 lighting headings |

Only the initial *Missing record* view changed among the 144 backgrounds. At that station the driver repeated the 480 × 270 colour frames with and without a crouching Amber Fitter. In WebGL, 326 background pixels changed and 9,165 pixels showed the actor. In Canvas, 207 background pixels changed and 8,982 showed the actor. Neither set of background changes overlapped the actor. All 720 visible masks and all 720 depth controls matched.

Chrome opened with ambience and footsteps off. Saved settings survived reload. Footsteps alone, turning in place, muting, hiding the tab and closing the waiting room preview passed on both builds. Spindle Quay repeated 160 fixed loft visits. All 38,720 [Frostwheel schedules](../../fallboard/sweep/README.md) matched without contact.

## Repeat

Run the [driver](../../../../qa/foilmark_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Use the original Latchmark and Foilmark publications and a fresh scratch directory. The checks create private databases and use ports 7256–7259, 7266–7269 and 7276–7277.

```powershell
python -B game/qa/foilmark_checks.py .local-check/latchmark-live .local-check/foilmark-live .local-check/foilmark-repeat
```

For separate runs use `--stage before` followed by `--stage after`. Finish `--suite native` before `--suite local` in each stage. Finish `--suite browser` before `--suite actor`. The `geometry`, `survey`, `salt` and `intervals` suites run independently. After collecting both sets, use `--suite verify` to write `verified/regression.json` under the scratch directory. Matching archived colour frames and postcard hashes requires the same browser and renderer.
