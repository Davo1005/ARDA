# Latchmark · route, room and browser checks

The [paired report](regression.json) compares [Chalkline](../../chalkline/checks/README.md) with Latchmark. Only the Rime Ferry revision changed. The 24 map responses retained the same layouts. Among 3,097 web files only the rail module and its gzip and Brotli copies changed. Each copy unpacked to the matching JavaScript source. All 144 atlas images matched. The driver also checked the served module and the six Rime Ferry images against each publication.

## Rime Ferry

Both teams reached both covers, both ramps and the ground bypass. At 60 Hz the four standing and crouching circuits reproduced eight raised crossings and four approaches to the hand release. The district checks covered 56 player routes, 12 room entries, all 16 seats both standing and crouching, and two bot patrols of 38 legs each. Maximum error on returning to a district starting point was 2 mm.

All 80 fixed visits and 16 pursuits finished without wall contact. The 128 opening races split 64 first entries per team. The medians were 3.400 s to first contact and 3.733 s to first deck entry. The same 37,358 of 92,160 moving sight samples were clear. No positions changed.

The room replay matched [Inkferry’s recorded outcomes](../../inkferry/checks/regression.json) for all 109 aim offsets.

| Test | Attempts | Intended target | Other players | Misses |
|---|---:|---:|---:|---:|
| Occupied starts | 167,424 | 0 | 0 | 167,424 |
| 53 local pairs, both directions and four stance pairs | 46,216 | 31,280 | 2,028 | 12,908 |
| Centre aim within the local set | 424 | 284 | 20 | 120 |

Each build ran two Classic rooms and two Gun Game rooms for 90 seconds each. Bots used their devices and hit each other in every room. Counts can vary with scheduling.

Keyboard and touch users could resume, complete, reload and replay the three-stop walk from Ticket window to Chart table. Both screen sizes completed the receiver, frozen gate and waiting ferry loop in each direction. Both orders of the seed trays were playable. The *Both banks* and *Hand release* views restored the camera and returned to the route. The browser releases movement after 18 cm. Frame timing changes the exact stopping point. Each run checks its own restored position and records the distance in the report.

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

Chrome opened with ambience and footsteps off. Saved settings survived reload. Footsteps alone, turning in place, muting, hiding the tab and closing the waiting room preview passed on both builds.

Spindle Quay repeated 160 fixed loft visits. All 38,720 [Frostwheel schedules](../../fallboard/sweep/README.md) matched without contact. Salt Archive retained all [256 shelf orders and six Amber 1 traces](../../undertow/checks/README.md), including the known contact on step 47.

## Repeat

Run the [driver](../../../../qa/latchmark_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Use the original Chalkline and Latchmark publications and a fresh scratch directory. The checks create private databases and use ports 7256–7259.

```powershell
python -B game/qa/latchmark_checks.py .local-check/chalkline-live .local-check/latchmark-live .local-check/latchmark-repeat
```

For separate runs use `--stage before` followed by `--stage after`. Finish `--suite native` before `--suite local` in each stage. The `browser`, `salt` and `intervals` suites run independently. After collecting both sets, use `--suite verify` to write `verified/regression.json` under the scratch directory. Matching the archived colour frames requires the same browser and renderer.
