# Airwave · Cinder Library and 24-world comparison

[The report](regression.json) pairs Nightpost with Airwave. Only Cinder Library changed revision, from `9c8398be7235` to `c839ad1f1f5a`. The 24 served arena definitions matched after the driver removed the revision field.

## Marbling

An open book and radio signal now appear on the north-facing sheet in the marbling court. The driver loaded every decorated world in Chrome. Only `cinder-endpaper-marbling` changed among 814 meshes. The 966 placements and all materials matched.

| Source geometry | Nightpost | Airwave |
|---|---:|---:|
| Marbling faces | 15,426 | 15,822 |
| Marbling vertices | 17,426 | 19,022 |
| Library faces | 24,642 | 25,038 |
| Library vertices | 41,652 | 43,248 |
| Faces across 24 worlds | 662,583 | 662,979 |

The script `marbling.js` and its gzip and Brotli copies changed. Both compressed files expanded to the expected script. All 144 atlas photographs matched. The two isolated servers returned the expected module and six Cinder Library photographs each.

## Cinder Library

| Control | Result per build |
|---|---|
| Access | All 16 starts, five cover positions, ramps and ground bypass for both teams |
| Bot navigation | 112 fixed visits and 16 pursuits without contact |
| Team and stance circuits | 128 routes, 24 crossings, 16 room visits and 40 sight checks |
| Returns | 128 door returns within 2 mm, 17 patrol turns per team |
| Spawn protection | 256 directed checks in two stances, zero clear centre lines or direct hits |
| Moving sight | 51,112 of 92,160 samples clear, no changed positions |
| Deck approaches | 32 paths, 21,232 positions and 128 races |

Cyan entered the deck first in 65 races, Amber in 62, with one tie. Median first contact came at 1.808 seconds and median first entry at 6.2 seconds. Cyan had multiple sight windows in 95 races. Four initial windows lasted a single tick. Holding the first arrival still preserved the same sight windows on both builds.

Two Classic and two Gun Game rooms ran per build, each with one stationary host and three bots. All three bots used devices in each room. Both builds recorded seven hits between bots in each Classic room. Each Gun Game room recorded eight hits between bots on Nightpost and seven on Airwave. The driver counted unique opposing hits in active play. A winning hit shown only in the final state can be absent. Live room counts depend on timing.

Key walk passed with keyboard and touch. Both runs visited Empty slot, Paper moth, Diamond key and Starling, resumed from the journal, restored an earlier checkpoint, reloaded the completed walk and replayed it. The report keeps the live stopping positions separately from the checkpoint tests.

## All 24 worlds

| Test | Result per build |
|---|---|
| Access | 384 starts, 150 cover positions, 96 deck rays and 31 active rooms |
| Fixed visits | 2,368 arrivals in 1,963,292 updates, zero contacts |
| Pursuits | 384 arrivals, six existing contacts and no empty plans |
| Opening races | 3,072 unchanged outcomes |
| Moving sight | 276,480 positions and 2,211,840 checks, 596,852 clear |
| Guided walks | 22 walks, 76 stops, 9,002 matching frames and 98 saved states |
| Travel | 286 paths, 196,788 matching frames and 24 story returns |
| Station cameras | 144 backgrounds, 48 colour frames per renderer, 720 actor masks and 720 depth controls matched |
| Renderer | 480 fixed views, 139,152 floor checks and 48 lighting headings |

Chrome started with ambience and footsteps off. Saved settings returned on reload. We checked footsteps alone, silent turns, mute, hiding the tab and closing the waiting room preview.

The 160 Spindle Quay loft visits and 38,720 Frostwheel schedules matched without contact. Salt Archive retained its six timing traces and 256 shelf orders, including the existing cabinet contact on step 47.

## Repeat

Use .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+ from the repository root. Keep the publications inside the checkout for the route fixtures. The driver starts temporary servers with separate databases on ports 7268, 7269, 7271, 7274, 7275, 7277 and 7279.

```powershell
python -B game/qa/airwave_checks.py .local-check/nightpost-live .local-check/airwave-live .local-check/airwave-repeat
```

The [driver](../../../../qa/airwave_checks.py) also accepts `--stage before` followed by `--stage after`. For split runs, start `--suite local` after `--suite native` builds the bot checker. Run `approaches`, `browser`, `geometry`, `salt` and `intervals` separately. Finish with `--suite verify` to produce `verified/regression.json` in scratch. Use the same renderer when repeating pixel tests.
