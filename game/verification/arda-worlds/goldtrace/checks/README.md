# Goldtrace · gameplay and scene checks

The [paired report](regression.json) compares [Foilmark](../../foilmark/checks/README.md) and Goldtrace. The [Mirror lane and Mirror crates photographs](../../foilmark/parallax/README.md) record the original problem. The 24 served layouts matched after separating their revision labels. Only the Parallax revision changed.

## Scope of the artwork

The browser assembled every map using its published loader, floor sampler and equipment pass. The other 23 sectors matched across 791 meshes, 653,268 source faces and 935 placements. In Parallax only the mirror rack, `frontline-screen-2`, changed. It grew from 602 to 640 faces. All 22 other meshes, all placements and all materials matched.

Of 3,097 web files, only the Sunletter module, its Brotli and gzip copies and the current front and machine photographs changed. Both compressed copies expanded to the source JavaScript. The other 142 atlas plates matched. The driver checked the final module and all six Parallax photographs against each served publication.

Four of 144 station backgrounds changed. Both Mirror crates views and both Blind interval views show the rack. The two Listening dish views matched. The driver repeated the Blind interval colour frames at 480 × 270 with and without a standing Cyan Fitter and checked the raw pixel hashes against the original station captures.

| Renderer | Changed background pixels | Actor pixels | Overlap |
|---|---:|---:|---:|
| WebGL | 23 | 12,365 | 0 |
| Canvas | 12 | 12,126 | 0 |

The actor covered the same pixels before and after. The changed pixels matched between empty and occupied frames. This readback covers the sampled Blind interval pose.

## Parallax

Both teams reached six cover positions, both ramp approaches and the ground bypass. All 48 fixed visits and 16 pursuits ended without wall contact. In 128 opening races Cyan entered first 63 times and Amber 65 times. Median times were 4.867 s to first contact and 4.917 s to first deck entry. The same 17,056 of 92,160 moving sight samples were clear. Player positions matched.

The four standing and crouching circuits at 60 Hz matched the [original Sunletter controls](../../sunletter/after-parallax-returns.json). They covered 48 player routes, 24 crossings, four room entries and 40 sight tests. Players returned within 2 mm of their starting points. All 16 seats in both stances supplied 128 door returns. The two patrols completed 62 legs in total.

On both builds bots used their devices and hit each other in two Classic rooms and two Gun Game rooms for 90 seconds each. Counts vary with scheduling. Mirror lane and Star dial returned to both the outpost and the route on keyboard and touch at 1120 and 320 px. The two stops restored their cameras and saved postcards.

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
| Stations | 720 actor masks, 720 depth controls and 48 colour frames per renderer |
| Rendering | 480 static views, 139,152 floor samples and 48 lighting headings |

Chrome opened with ambience and footsteps off. Saved choices survived a reload. Footsteps alone, turning in place, muting, hiding the tab and closing the waiting room preview passed on both builds.

Spindle Quay reproduced 160 fixed loft visits. All 38,720 Frostwheel schedules matched without contact. Salt Archive retained the same 256 shelf orders, including the known cabinet contact on step 47, and the same six timing traces.

## Repeat

Run the [driver](../../../../qa/goldtrace_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded publications and a fresh scratch directory. Private servers use separate databases on ports 7256–7259, 7268–7269, 7271 and 7276–7277.

```powershell
python -B game/qa/goldtrace_checks.py .local-check/foilmark-live .local-check/goldtrace-live .local-check/goldtrace-repeat
```

To split the run, use `--stage before` then `--stage after`. Finish `--suite native` before `--suite local`, and `--suite browser` before `--suite actor`. The `geometry`, `salt` and `intervals` suites run independently. Use `--suite verify` after collecting both sets. It writes `verified/regression.json` under the scratch directory. Matching archived colour frames requires the same browser and renderer.
