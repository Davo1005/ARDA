# Daypost · Parallax and 24-world comparison

[The report](regression.json) compares [Crestmail](../../crestmail/checks/README.md) and Daypost in isolated servers. Parallax kept revision `3591fa4f0d3a`. All 24 served arenas, their revisions and all 144 atlas photographs matched.

## What changed

Only `frontline-tour.js` and its Brotli and gzip copies changed among 3,097 web files. Both compressed copies expanded to the matching script in each build. The servers returned the expected script and all six Parallax atlas plates. The driver checked that using an overview of the radio at the `letter` and `clear` story stops accounted for the entire script change. The coordinates, dialogue, puzzle and other stops stayed intact.

## What stayed in view

The comparison holds the camera and magnification fixed. It checks the scene independently of the zoom selected by the story. Chrome produced identical meshes, materials and placements across 24 worlds, including the Parallax front case. The scene totals were 814 meshes, 663,487 faces and 966 placements.

All 144 station backgrounds matched, as did 48 colour frames per renderer, 720 actor masks and 720 depth controls. The extra 480 × 270 captures matched pixel for pixel with and without a Cyan Fitter in slot 18. The table counts pixels contributed by that actor in each view.

| View | WebGL | Canvas |
|---|---:|---:|
| Listening dish | 20,976 | 20,683 |
| Blind interval | 12,365 | 12,126 |

## Parallax

Both teams reached six cover positions, both ramps and the ground bypass from the 16 starts. The deterministic results matched the [Goldtrace controls](../../goldtrace/checks/regression.json).

| Check | Result per build |
|---|---|
| Team and stance circuits | 48 routes, 24 crossings, four room visits and 40 sight tests |
| Door returns and patrols | 128 door returns within 2 mm and 31 turns per team |
| Spawn protection | 256 directed checks, zero clear centre lines and zero direct hits |
| Dome visibility | 70 clear checks out of 96 |
| Bot travel | 48 fixed visits and 16 pursuits without contact |
| Moving sight | 17,056 clear checks of 92,160 with no position changes |
| Deck races | 63 Cyan and 65 Amber first entries |

Mirror lane and Star dial passed on touch at 320 px and keyboard at 1120 px. We checked saved viewpoints, travel, postcards, scenic returns and both route exits.

### Live rooms

Every 90-second sample had one stationary host and three bots. All three bots used devices in all eight samples. The table counts observed impacts between bots during play. A winning hit visible only in the final state can be absent.

| Mode | Crestmail samples | Daypost samples |
|---|---|---|
| Classic | 14, 12 | 10, 9 |
| Gun Game | 12, 12 | 9, 10 |

The live runs use independent clocks. Their hit totals vary even within a build. [Crestmail's fixed-clock trials](../../crestmail/checks/README.md#matched-room-clocks) show how scheduling can affect counts. This pass did not record or replay the individual intervals.

The two server DLLs have different file hashes. [A separate comparison](../../../../qa/daypost_checks_methods.cs) read the metadata in definition order, including each method's declaring namespace, type, name, signature and body. 3,987 compiled method bodies matched, with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4` for the combined records.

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

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep publications inside the checkout for route fixtures. The [driver](../../../../qa/daypost_checks.py) uses private databases and ports 7256–7259, 7268, 7269, 7271, 7276, 7277, 7288 and 7289.

```powershell
python -B game/qa/daypost_checks.py .local-check/crestmail-live .local-check/daypost-live .local-check/daypost-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/crestmail-live .local-check/daypost-live
```

The Python driver also accepts `--stage before` followed by `--stage after`. For split runs, the local test needs the native bot checker and the actor capture needs the browser station records. Use `--suite verify` to write `verified/regression.json` under scratch. Repeat pixel checks on the same browser and renderer.
