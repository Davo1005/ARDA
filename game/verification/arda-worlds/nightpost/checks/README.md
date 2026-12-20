# Nightpost · Coil Market and 24-world comparison

The [results](regression.json) compare the Quilltip and Nightpost publications. Only Coil Market changed revision, from `edff7fba508b` to `1d744add601a`. All 24 arena responses matched after removing the revision field.

## Artwork

Three paper birds cross the lamps above the print houses on one side of the courier. Two scanners inspect the trays on the other side. The V on the envelope has a slightly deeper notch.

The `goldfold-shelter` mesh gained 136 source faces, from 260 to 396. Coil Market now has 61,678 source faces in 45 meshes and 44 placements. Across all 24 sectors, we counted 662,583 faces, 814 meshes and 966 placements. Materials and placements matched, as did the other 813 meshes.

Only `assets/worlds/tokyo/shelter.js` and its gzip and Brotli copies changed among 3,097 web files. Both compressed copies expanded to the correct script. All 144 atlas photographs matched. The two private servers returned the expected script and six Coil Market photographs each.

## Coil Market

| Control | Result on each build |
|---|---|
| Both teams | Nine cover positions, both ramps and the ground bypass accessible |
| Bot travel | 160 fixed visits and 16 pursuits without contact |
| Sight | 40,476 of 92,160 moving samples clear, zero changed positions |
| Starts | 256 directed tests across two stances, no clear centre line or direct hit |
| Shelter | 16 shelter walks and 16 paired motion tests |
| Team and stance circuits | 240 routes, 32 room visits, 16 crossings and 416 door returns |
| Patrols | 13 turns per team and 160 courier legs |
| Deck access | 32 approaches, 23,746 positions and 128 races, 64 first entries per team |

The driver checked ten sets of movement, sight and return records against the [Quilltip digests](../../quilltip/checks/regression.json) before reusing their counts. Cyan had multiple sight windows in 79 races. Holding the first arrival still changed the sight windows in the same 14 assignments.

The [rear locker tests](../../../../qa/CoilFoot/README.md) matched all 1,152 moving frames and 32 stationary controls. Recipients and misses stayed the same across 10,368 moving shots and 204 control shots.

Each build ran two Classic and two Gun Game rooms, observed for 90 seconds each. All three bots used devices in each room. Impact counts varied in live play. The [Classic replay](rooms.md) checked the same 47 schedules across four server and artwork combinations.

## Explore and sound

On phone and desktop, Market walk resumed and replayed through Fish counter, Indigo curtains and Soba kitchen. Locker row and Sorting tray restored the saved views after movement and scenic mode. Both postcard checks passed. Live movement stopped within 12 mm of the other run's position. Each return restored its own saved position. The desktop Sorting tray zoom headings differed by less than 10⁻¹⁶ radians.

Carry mail made 43 choices at each of 320 and 1120 px. Both runs covered the two gate numbers, the V on the seal, the wrong locker, the scanner and the winged slot, then posted the letter and replayed the receipt. Camera and story records matched Quilltip, including the reduced-motion run.

Ambience and footsteps started off in Chrome. Saved choices returned on reload. We checked footsteps alone, silent turns, mute, hiding the tab and closing the waiting room preview.

## All 24 worlds

| Test | Result per build |
|---|---|
| Starts and access | 384 starts, 150 cover positions, 96 deck rays and 31 active rooms |
| Bot visits | 2,368 arrivals in 1,963,292 updates, no wall contacts |
| Pursuits | 384 arrivals, six existing contacts and no empty plans |
| Races | 3,072 unchanged outcomes |
| Sight | 276,480 positions and 2,211,840 checks, 596,852 clear |
| Walks | 22 walks, 76 stops, 9,002 matching frames and 98 saved states |
| Travel | 286 paths, 196,788 matching frames and 24 story returns |
| Fixed cameras | 144 backgrounds, 48 colour frames per renderer, 720 actor masks and 720 depth controls matched |
| Renderer | 480 fixed views, 139,152 floor checks and 48 lighting headings |

Spindle Quay retained 160 loft visits. Frostwheel matched all 38,720 schedules without contact. Salt Archive retained its six timing traces and 256 shelf orders, including the existing cabinet contact on step 47.

## Repeat

Use .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+ from the repository root. Keep the publications in the checkout so the route fixtures can find their archives. The servers use separate databases on ports 7268, 7269, 7271, 7274, 7275, 7277 and 7279.

```powershell
python -B game/qa/nightpost_checks.py .local-check/quilltip-live .local-check/nightpost-live .local-check/nightpost-repeat
```

The [driver](../../../../qa/nightpost_checks.py) extends the Quilltip suite. To split the run, use `--stage before` followed by `--stage after`. Start `--suite local` after `--suite native` builds its bot checker. Run `approaches`, `browser`, `geometry`, `salt` and `intervals` separately. Use `--suite verify` to write `verified/regression.json` in scratch. Repeat pixel checks on the same browser and renderer.
