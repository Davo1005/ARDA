# Boundleaf · Cinder Library and 24-world comparison

[The results](regression.json) compare [Airwave](../../airwave/checks/README.md) with Boundleaf. Only Cinder Library changed revision, from `c839ad1f1f5a` to `33336ba5c428`. The 24 served arena definitions matched after the driver removed the revision field.

## Marbling rack

A strip of book cloth with five diamond stitches now covers the joint between the hanging sheets. Bronze fittings and fluted oak boards finish both ends of the rack. The driver loaded each decorated sector in Chrome and compared all 814 meshes, 966 placements and material lists. Only `cinder-endpaper-marbling` changed.

| Source geometry | Airwave | Boundleaf |
|---|---:|---:|
| Marbling faces | 15,822 | 16,300 |
| Marbling vertices | 19,022 | 19,762 |
| Library faces | 25,038 | 25,516 |
| Library vertices | 43,248 | 43,988 |
| Faces across all worlds | 662,979 | 663,457 |

Both compressed copies of `marbling.js` expanded to the matching source. The script and these two copies were the only changes among 3,097 web files. All 144 atlas photographs matched. We fetched the script and all six Cinder Library photographs from both isolated servers.

## Cinder Library

The two teams reached all five cover positions, both ramps and the ground bypass. All 256 directed spawn checks across two stances had blocked sight and no direct hits. The 112 fixed visits and 16 pursuits finished without contact. Of 92,160 moving sight samples, 51,112 were clear and none changed.

| Check | Matched result |
|---|---|
| Team and stance circuits | 128 routes, 24 crossings, 16 room visits and 40 sight checks |
| Returns | 128 door returns within 2 mm and 17 patrol turns per team |
| Deck approaches | 32 paths, 21,232 positions and 128 races |
| First entries | 65 Cyan, 62 Amber and one tie |
| Median times | First sight at 1.808 seconds and first deck entry at 6.2 seconds |

Cyan had multiple sight windows in 95 races. Four initial windows lasted one tick. Holding the first arrival still preserved the sight windows on both builds.

Two Classic and two Gun Game rooms ran for 90 seconds each per build, with one stationary host and three bots. All three bots used devices in every room. Each Classic room recorded nine hits between bots on Airwave and seven on Boundleaf. All four Gun Game rooms recorded seven each. Live hit counts depend on timing. The test counts unique opposing hits published during play. A winning hit seen only in the final state can be absent.

Key walk resumed and replayed on touch and keyboard. Both runs visited Empty slot, Paper moth, Diamond key and Starling. The journal, saved checkpoint and final clue worked. Live stopping positions are recorded separately from checkpoint comparisons.

## All 24 worlds

| Check | Result per build |
|---|---|
| Access | 384 starts, 150 cover positions, 96 deck rays and 31 active rooms |
| Fixed visits | 2,368 arrivals in 1,963,292 updates and zero wall contacts |
| Pursuits | 384 arrivals, six existing contacts and no empty plans |
| Opening races | 3,072 unchanged outcomes |
| Moving sight | 276,480 positions and 2,211,840 checks with 596,852 clear |
| Guided walks | 22 walks, 76 stops, 9,002 matching frames and 98 saved states |
| Travel | 286 paths, 196,788 matching frames and 24 story returns |
| Station cameras | 144 backgrounds, 48 colour frames per renderer, 720 actor masks and 720 depth controls matched |
| Renderer | 480 fixed views, 139,152 floor checks and 48 lighting headings |

Chrome started with ambience and footsteps off and restored saved settings on reload. The checks covered footsteps alone, silent turns, mute, hiding the tab and closing the waiting room preview.

The 160 Spindle Quay loft visits and 38,720 Frostwheel schedules matched without contact. Salt Archive retained its six timing traces and 256 shelf orders, including the existing cabinet contact on step 47.

## Repeat

Use .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+ from the repository root. Keep both publications in the checkout so the route fixtures can find their archives. The driver uses isolated databases and ports 7268, 7269, 7271, 7274, 7275, 7277 and 7279.

```powershell
python -B game/qa/boundleaf_checks.py .local-check/airwave-live .local-check/boundleaf-live .local-check/boundleaf-repeat
```

The [driver](../../../../qa/boundleaf_checks.py) extends [the Airwave suite](../../../../qa/airwave_checks.py) and checks the deterministic Cinder Library results against the saved Airwave report. It accepts `--stage before` followed by `--stage after` and writes `verified/regression.json` in scratch. Use the same renderer for repeat pixel comparisons.
