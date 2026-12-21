# Crestmail · Parallax and 24-world comparison

[The results](regression.json) compare [Stitchrail](../../stitchrail/checks/README.md) with Crestmail. Only Parallax changed revision, from `86bce7095986` to `3591fa4f0d3a`. All 24 served arena definitions matched after removing the revision field.

## Front case

An embroidered badge on each face of the case shows two snowy peaks above the folds of an envelope. Chrome assembled each decorated world. Only `frontline-salvage` changed among 814 meshes. All 966 placements and the material lists matched.

| Source geometry | Stitchrail | Crestmail |
|---|---:|---:|
| Case faces | 492 | 616 |
| Case vertices | 1,154 | 1,726 |
| Parallax faces | 9,153 | 9,277 |
| Parallax vertices | 25,191 | 25,763 |
| Faces across 24 worlds | 663,363 | 663,487 |

Both compressed copies of `aperture.js` expanded to their matching release script. Only the Listening dish photograph (`02-crew-now.webp`) changed among the 144 atlas photos. The two isolated servers returned the expected script and six Parallax photographs each.

## Station cameras

Among 144 station backgrounds, only the ordinary Listening dish view changed. Its magnified view matched. All 48 standard colour frames per renderer matched. The Blind interval view matched with and without a standing Cyan Fitter in slot 18. All 720 actor masks and 720 depth controls matched across the 24 sectors.

For the extra Listening dish capture, a 21-tick trial fell short of the 2 m target. We used 15 forward ticks to place the same Fitter 1.5 m from the camera. At 480 × 270 the changed pixels matched exactly between the empty and occupied views. None intersected the actor contribution.

| Renderer | Changed background pixels | Actor pixels | Overlap |
|---|---:|---:|---:|
| WebGL | 4,815 | 20,976 | 0 |
| Canvas | 4,757 | 20,683 | 0 |

## Parallax

Both teams reached the six cover positions, both ramps and the ground bypass from the 16 starts. The driver also checked the deterministic records against the [Goldtrace report](../../goldtrace/checks/regression.json).

| Check | Result per build |
|---|---|
| Team and stance circuits | 48 routes, 24 crossings, four room visits and 40 sight tests |
| Door returns and patrols | 128 door returns within 2 mm and 31 turns per team |
| Spawn protection | 256 directed checks, zero clear centre lines and zero direct hits |
| Dome visibility | 70 clear checks out of 96 |
| Bot travel | 48 fixed visits and 16 pursuits without contact |
| Moving sight | 17,056 clear checks out of 92,160 with no position changes |
| Deck races | 63 Cyan and 65 Amber first entries |
| Median times | First sight at 4.867 seconds and first deck entry at 4.917 seconds |

Two Classic and two Gun Game rooms ran for 90 seconds each per build with one stationary host and three bots. All three bots used devices in each room. Each Classic sample counted 12 hits between bots in Stitchrail and 8 in Crestmail. Each Gun Game sample counted 17 and 9 respectively. Live counts vary with timing. Only unique opposing impacts from playing states count. A winning hit seen only in the final state can be absent.

Mirror lane and Star dial passed on touch at 320 px and keyboard at 1120 px. We checked the saved viewpoint, travel and postcard at each outpost, plus scenic return and both route exits.

## Matched room clocks

[The replay](../../../../qa/crestmail_checks_rooms.py) ran 64 schedules in each mode across four combinations of the two server assemblies and two client directories. Each room had a stationary Cyan host and three bots. All 512 runs used a controlled clock. The first 47 schedules repeat [the archived intervals](../../../../qa/sealcut_rooms.py). The remaining 17 cycle through 41 seeded intervals between 35 and 55 ms.

For a given mode and schedule, all four combinations matched exactly. The comparison covers every player's per-tick position, facing, health, armour, active device, pulse counter and respawn sequence. Impact times, shooter and target seats, finish times and winners also matched.

| Mode | Hits between bots, min / median / max | Hits on host, min / median / max | Schedules with all three bots active |
|---|---:|---:|---:|
| Classic | 5 / 10 / 17 | 1 / 2 / 5 | 64 of 64 |
| Gun Game | 5 / 12 / 22 | 1 / 5 / 11 | 64 of 64 |

An alternating 44/45 ms clock reproduced both Stitchrail hit totals on every server and web combination. Classic produced 12 hits on bots and one on the host. Gun Game produced 17 and two. The Crestmail results were also possible in every combination. A 52 ms clock reproduced the eight Classic bot hits and five host hits. A 45 ms clock reproduced the nine Gun Game bot hits and five host hits. Changing the clock alone changed the hit totals. The live observations did not record each tick interval, so these replays cannot reconstruct the exact sequence in a live room.

In `parallax.fixedRooms`, `fields` gives the column order of each mode's `outcomes` array. Rows follow the schedule order in the driver. Times are milliseconds. The winner is a team in Classic and a seat in Gun Game. The `crosses` keys put the server first and the web directory second. Raw traces stay in the scratch directory.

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

The 160 Spindle Quay loft visits and 38,720 Frostwheel schedules matched without contact. Salt Archive retained its six timing traces and 256 shelf orders, including the existing cabinet contact on step 47.

## Repeat

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the publications inside the checkout for access to route fixtures. The [driver](../../../../qa/crestmail_checks.py) uses private databases and ports 7256–7259, 7268, 7269, 7271, 7276, 7277, 7288 and 7289.

```powershell
python -B game/qa/crestmail_checks.py .local-check/stitchrail-live .local-check/crestmail-live .local-check/crestmail-repeat
```

The [Goldtrace suite](../../../../qa/goldtrace_checks.py) also accepts `--stage before` followed by `--stage after`. For split runs, the local test needs the native bot checker and the actor capture needs the browser station records. Use `--suite verify` to write `verified/regression.json` under scratch. Repeat pixel checks on the same browser and renderer.
