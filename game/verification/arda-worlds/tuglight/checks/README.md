# Tuglight · Breakwater and all 24 worlds

The [paired report](regression.json) compares [Goldtrace](../../goldtrace/checks/README.md) with Tuglight. Only Breakwater received a new map revision. All 24 layout responses matched after separating their revision labels.

## Explore

The [earlier Transfer hose photographs](../../goldtrace/tug/README.md) showed the same wheelhouse window during the timer choice and after a successful delivery. In Tuglight the water mark appears when the visitor raises the flag.

Chrome followed the public controls on touch at 360 × 740 and keyboard at 1920 × 1200. Each run visited the five sand timers, took the wrong hook and tank branches, recovered, raised and lowered the flag, then revisited the first two timers and returned to the original camera. The test sampled both 1× and 2× at each stop.

All 60 camera poses and canvas sizes matched. The 56 frames outside delivery matched byte for byte. Only the four **Raise flag** frames changed. The earlier photographic check supplied independent pixel hashes for both zoom levels at Transfer hose. All four pre-delivery hashes matched on both builds.

The test uses reduced motion and passes 1,250 ms to the Explore renderer while keeping navigation and browser input on their usual clocks. In the initial unpinned run the 1× Battery feed scene varied with render time, including two visits from the same desktop pose in one build. Matching render time removed that difference. The report stores one raw RGBA digest per matched frame and both digests for delivery.

## Scene and publication

The browser assembled the same 814 meshes, 662,421 source faces and 966 placements across the 24 maps. Materials matched too. Breakwater retained 34 meshes, 19,063 faces and 35 placements. The water mark is drawn at viewing time. All 144 station backgrounds matched.

Of 3,097 web files, only `client.js`, the Breakwater scene and signal modules, and their gzip and Brotli copies changed. All compressed copies expanded to the matching source. The 144 atlas photographs were identical. The driver fetched all three scripts and six Breakwater photographs from each publication.

## Breakwater

Both teams could reach 12 cover positions, both ramps and the ground bypass. The 64 fixed visits and 16 pursuits ended without contact. Of 128 opening races Cyan and Amber each entered first 63 times, with two ties. Median first contact occurred at 2.15 s and median deck entry at 5.017 s. The same 40,040 of 92,160 moving sight samples were clear.

Four standing and crouching circuits at 60 Hz repeated 120 routes, 16 crossings, eight room entries and 48 sight tests. Players returned within 2 mm of their starts. Two bot patrols completed 42 legs. Eight paired motion traces and eight shelter walks matched. Across 120,336 shots at fixed opening positions, the same 2,040 caused damage with identical victims. The test samples 109 aim angles and keeps bystanders standing.

All three bots used their devices and bots hit one another in each 90-second room, with two Classic and two Gun Game samples per build. Counts vary with scheduling. The Torn net walk resumed and replayed on keyboard and touch. Transfer hose and Battery feed restored the route and outpost cameras and saved postcards at 320 and 1120 px.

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

Run the [driver](../../../../qa/tuglight_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded publications and a fresh scratch directory. Private servers use separate databases on ports 7256–7259, 7268–7269, 7271 and 7276–7277.

```powershell
python -B game/qa/tuglight_checks.py .local-check/goldtrace-live .local-check/tuglight-live .local-check/tuglight-repeat
```

To split the run, use `--stage before` then `--stage after`. Finish `--suite native` before `--suite local`. The `geometry`, `browser`, `explore`, `salt` and `intervals` suites run independently. Use `--suite verify` after collecting both sets. It writes `verified/regression.json` under the scratch directory. Matching archived colour frames requires the same browser and renderer.
