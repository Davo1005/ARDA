# Twinfoil · Opal Viaduct and all 24 worlds

The [paired report](regression.json) compares [Sealwake](../../sealwake/checks/README.md) with Twinfoil. The [earlier study](../../sealwake/post/README.md) tested the divider between two gold strips on post 30. Only Opal Viaduct received a new map revision. The layouts served by all 24 maps matched after separating their revision labels.

## Two views of the same post

Chrome followed **Find the kite** via the ticket to the stranded car, then **Fly signal** through both posts, the vane, launch, stall, recovery, delivery and restart. It used touch at 360 × 740 and keyboard at 1920 × 1200. All 64 cameras and canvas dimensions matched at the two zoom levels.

Only **Two** and **Gold** changed. These stops face opposite ends of the same post. Each changed pixel intersects the projected upper or lower band of the divider, allowing for the half-pixel distance from the centre to the edge of a pixel. Both bands changed in every view. The other 56 frames matched byte for byte, including all kite flight poses.

| Viewport | Two at 1× | Two at 2× | Gold at 1× | Gold at 2× |
|---|---:|---:|---:|---:|
| 360 × 740 | 66 | 178 | 105 | 378 |
| 1920 × 1200 | 670 | 2,290 | 1,280 | 5,054 |

Counts measure pixels with any RGB change on the Explore canvas. The driver compares the raw frame hashes and verifies each changed pair against lossless captures in the scratch directory. It uses reduced motion and samples the renderer at 1,250 ms. These samples check the location of the edit. They cannot establish recognition during play.

The separate Waypost tour took 40 steps each on touch at 320 px and keyboard at 1120 px. All clues, returns, retries, zoom states and poses matched after rounding Waypost yaw to 12 decimal places. The first van view on touch differed by approximately 0.00000000000000003 radians. The four-stop walk from Kite chart to Broken rail resumed and replayed. Footpath chart and Stranded car restored the route and outpost cameras and saved postcards.

## Scene and publication

The browser assembled the same 780 meshes, 644,734 source faces and 915 placements across the other 23 maps. The only changed mesh in Opal Viaduct was `waypost-cues`, from 425 to 429 faces. Total faces in the map rose from 17,687 to 17,691. All other 33 meshes, all 51 placements and all materials matched. All 144 station backgrounds matched.

Of 3,097 web files only `assets/worlds/opal-viaduct/waypost.js` and its Brotli and gzip copies changed. Both compressed files expanded to the matching JavaScript. All 144 atlas photographs were identical. The driver fetched the script and six Opal photographs from each publication.

## Movement and sight

Both teams reached eight cover positions, both ramps and the ground bypass. All 144 fixed visits ended without wall contact. All 16 pursuits arrived with the same two contacts, one each for Cyan 8 and Amber 2. The same 11,616 of 92,160 moving sight samples were clear. None of 256 directed opposing starts across both stances had a clear centre line or a direct hit.

Four 60 Hz standing and crouching circuits retained 112 routes, 24 crossings, 12 room entries and 232 sight checks. Players returned within 2 mm of their starts. Both patrols completed 45 legs apiece. All 16 seats in both stances supplied 192 door returns. Eight close-up walks, eight paired motion traces and eight shelter walks matched.

The [deck arrival test](../../../../qa/OpalArrivals/README.md) matched 31,640 positions across 32 approaches and 128 contact opportunities. Each team entered first in 64 races. Median first contact was 4.767 s and median first deck entry was 13.783 s. The teams’ individual median arrival times remained 13 ticks apart. The opening test for Cyan 8 and Amber 1 reproduced the same recipients and misses for 3,904 shots. It covered duels, occupied rooms and each single bystander omission.

All three bots used their devices and bots hit one another in each 90-second room, with two Classic and two Gun Game samples per build. Counts vary with scheduling.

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

Run the [driver](../../../../qa/twinfoil_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded publications and a fresh scratch directory. Private servers use separate databases on ports 7256–7259, 7268–7269, 7271 and 7276–7277.

```powershell
python -B game/qa/twinfoil_checks.py .local-check/sealwake-live .local-check/twinfoil-live .local-check/twinfoil-repeat
```

To split the run, use `--stage before` then `--stage after`. Finish `--suite native` before `--suite local`. The `geometry`, `browser`, `explore`, `salt` and `intervals` suites run independently. Use `--suite verify` after collecting both sets. It writes `verified/regression.json` under the scratch directory. Matching archived colour frames requires the same browser and renderer.
