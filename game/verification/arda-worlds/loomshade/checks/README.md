# Loomshade · Opal Viaduct and all 24 worlds

The [paired report](regression.json) compares [Twinfoil](../../twinfoil/checks/README.md) with Loomshade. Only the Opal Viaduct map revision changed. All 24 served layouts matched after separating their revision labels.

## The watch lens

After the visitor chooses **Star**, the centre of the machine's eye moves towards the near spar of the kite. Three reflections appear between the lens and the sail. The crew's two pennants keep their original timing.

We replayed the published scene at the actual overlook camera for 121 samples per stage, from 0 to 5 seconds at 24 Hz. Launch, stall and soar matched at all 363 samples. The first frame of the successful delivery matched too. Only the next 120 delivery frames changed.

| Event | Tick | Time in seconds |
|---|---:|---:|
| First reflection appears | 9 | 0.375 |
| Second reflection appears | 14 | 0.583 |
| Centre of the lens stops moving | 17 | 0.708 |
| Third reflection appears | 19 | 0.792 |
| All reflections reach full size | 25 | 1.042 |

The measured distance from the pupil centre to the near spar decreased on each tick until it settled, from 2.016 m to 1.914 m. We checked the centres of all three reflections against the mount and the real sail tip. Each reflection adds two faces. The sail, tether, drone frame, three outer rings and pennants matched at every sample. Each stage's reduced-motion and held frames matched its own five-second endpoint.

The 484 corresponding active-room calls returned only the original 108 survey-light faces. Clearing the signal restored those lights alone. These checks exercise the scene function. They do not measure player recognition.

## Explore

Chrome followed **Find the kite** through the ticket and crossing, then **Fly signal** through both posts, the vane, launch, stall, recovery, delivery and restart. It used touch at 360 × 740 and keyboard at 1920 × 1200. All 64 camera poses and canvas dimensions matched. Only **Star** changed. The other 60 frames retained their raw pixel hashes, including both updated gold-strip views from Twinfoil.

| Viewport | Changed pixels at 1× | Changed pixels at 2× |
|---|---:|---:|
| 360 × 740 | 62 | 225 |
| 1920 × 1200 | 828 | 3,238 |

Counts measure pixels with any RGB difference on the Explore canvas. The driver verifies each changed pair against lossless images in scratch. It uses reduced motion and samples the renderer at 1,250 ms. The separate scene test above checks the intervening motion.

The Waypost tour repeated 40 steps each at 320 and 1120 px. Five van visits differed in yaw by less than 0.00000000000000006 radians. Rounding yaw to 12 decimal places reproduced the archived tour. The four-stop walk from Kite chart to Broken rail resumed and replayed. Footpath chart and Stranded car restored the route and outpost cameras and saved postcards.

## Publication

The browser assembled identical static geometry across all 24 maps, with 814 meshes, 662,425 source faces and 966 placements. Materials and all 144 station backgrounds matched. Opal Viaduct retained 34 meshes and 17,691 faces, including the 429 faces on the waypost mesh.

Of 3,097 web files only `assets/worlds/opal-viaduct/kitewire.js` and its Brotli and gzip copies changed. Both compressed files expanded to the matching source. All 144 atlas photographs were identical. The driver fetched the script and six Opal photographs from each publication.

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

Run the [driver](../../../../qa/loomshade_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded publications and a fresh scratch directory. Private servers use separate databases on ports 7256–7259, 7268–7269, 7271 and 7276–7277.

```powershell
python -B game/qa/loomshade_checks.py .local-check/twinfoil-live .local-check/loomshade-live .local-check/loomshade-repeat
```

To split the run, use `--stage before` then `--stage after`. Finish `--suite native` before `--suite local`. The `geometry`, `browser`, `explore`, `salt` and `intervals` suites run independently. Use `--suite verify` after collecting both sets. It writes `verified/regression.json` under the scratch directory. Matching archived colour frames requires the same browser and renderer.
