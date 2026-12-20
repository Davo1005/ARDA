# Sealwake · Tideglass Works and all 24 worlds

The [paired report](regression.json) compares [Tuglight](../../tuglight/checks/README.md) with Sealwake. Only Tideglass Works received a new map revision. The layouts served by all 24 maps matched after separating the revision labels.

## Checking the seals

The [original tour](../../tuglight/ferry/README.md) showed an identical middle flask when the two carriers docked and when the visitor checked their seals. The [private trial](../../tuglight/seal/README.md) tested lighting the dark wax on the middle flask.

Chrome followed the public controls with touch at 360 × 740 and keyboard at 1920 × 1200. Both runs covered the jammed arm, the wrong gate, both recoveries, the first delivery, Replay, a second tow and Rewind. Returning to the start restored the original camera.

| Comparison at 1× and 2× | Result |
|---|---|
| Camera pose and canvas size | 60 of 60 matched |
| Frames before checking and after reset | 56 of 56 matched byte for byte |
| Check seals | All four frames changed |
| Fully docked before Check seals | Middle seal stayed dark |
| Replay and Rewind | Both restored the load frame |

The test uses reduced motion, which takes the flasks to their final positions immediately. It reads the actual travel value and verification flag passed to the renderer. The flag was set only during **Check seals** in Sealwake, including after manual zoom changes. At 2× the load, docked and checked camera poses and travel values matched the earlier tour. The test samples the renderer at 1,250 ms and leaves the navigation clock unchanged. The report stores one raw RGBA digest per matched frame and both digests for changed frames. This check covers the endpoints of travel.

## Scene and publication

All 814 meshes, 662,421 source faces, 966 placements and their materials matched across 24 worlds. Tideglass Works retained 27 meshes, 9,969 faces and 27 placements. All 144 station backgrounds matched.

Of 3,097 web files only `client.js`, `assets/worlds/tideglass-works/water-run.js` and their Brotli and gzip copies changed. The compressed files expanded to the matching JavaScript. All 144 atlas photographs were identical. The driver fetched both scripts and six Tideglass photographs from each publication.

## Tideglass Works

Both teams reached four cover positions, both ramps and the ground bypass. All 80 fixed visits and 16 pursuits ended without contact. The same 34,974 of 92,160 moving sight samples were clear. None of 256 directed opposing starts across both stances had a clear centre line or a direct hit.

The four 60 Hz standing and crouching circuits retained 88 routes, 32 crossings, 12 room entries and 136 sight checks. Players returned within 2 mm of their starts. Both patrols completed 41 legs apiece. All 16 seats in both stances supplied 96 door returns. Eight close-up walks at Sealed flasks and Half-raised gate matched.

The [deck arrival test](../../../../qa/TideglassArrivals/README.md) matched 27,054 positions across 32 approaches and 128 contact opportunities. Amber entered first in 72 races and Cyan in 56. Median first contact was 3.225 s and median first deck entry was 12.6 s. The existing gap between the teams’ median arrival times remained 1.625 s. Cyan reached the ramp 1.608 s later and took one extra tick to climb. This comparison uses prescribed routes and inputs.

All three bots used their devices and bots hit one another in each 90-second room, with two Classic and two Gun Game samples per build. Counts vary with scheduling. The four-stop Float Hall walk resumed at the same 0.24 m deck height on keyboard and touch. Sealed flasks and Half-raised gate restored the outpost and route cameras and saved postcards at 320 and 1120 px.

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

Run the [driver](../../../../qa/sealwake_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded publications and a fresh scratch directory. Private servers use separate databases on ports 7256–7259, 7268–7269, 7271 and 7276–7277.

```powershell
python -B game/qa/sealwake_checks.py .local-check/tuglight-live .local-check/sealwake-live .local-check/sealwake-repeat
```

To split the run, use `--stage before` then `--stage after`. Finish `--suite native` before `--suite local`. The `geometry`, `browser`, `explore`, `salt` and `intervals` suites run independently. Use `--suite verify` after collecting both sets. It writes `verified/regression.json` under the scratch directory. Matching archived colour frames requires the same browser and renderer.
