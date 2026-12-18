# Crossings and opening routes

[Compare the 24 approaches](index.html) · [First release and environment notes](../frontlines/README.md) · [First-release views](../frontlines/index.html)

Open the local gallery and drag the divider. Each pair uses the new approach camera on both releases. The left image shows `582671b`. The right image shows the new crossing. On maps where a ramp moved, its former position can lie outside the frame. All 24 images come from the game renderer at 800 × 450. The earlier album shows each sector before its first overhaul.

In **Explore world**, choose **Visit front line**, **Visit crossing**, then **Visit machine** or **Visit outpost**. Walk forward at the second stop to climb and descend. **Return to start** restores the original view and zoom. The three stops follow the field story from one side of the conflict to the other. The controls only move the local exploration camera. Existing districts retain their signs, journal entries and network IDs.

## Three contested openings

Each of 64 opposing seat combinations ran twice per build with the actors swapping teams. Both walked at 60 Hz under server movement rules. First sight requires a clear standing torso line and a successful pulse test. Entry requires grounded feet on the flat deck. Neither actor dealt damage. These measurements cover route timing. Human tactics, aim and match wins remain untested.

| Sector | Median first sight in seconds | Median Cyan arrival | Median Amber arrival | First entries, Cyan / Amber / tied |
|---|---:|---:|---:|---:|
| [Rosevault](index.html#view-24) | 0.900 → 1.850 | 6.542 → 6.542 | 6.283 → 6.808 | 61 / 65 / 2 → 64 / 64 / 0 |
| [Breakwater](index.html#view-03) | 1.392 → 1.375 | 7.133 → 6.200 | 4.317 → 6.592 | 17 / 109 / 2 → 66 / 62 / 0 |
| [Rime Ferry](index.html#view-22) | 1.875 → 3.400 | 9.308 → 4.692 | 4.258 → 4.250 | 0 / 128 / 0 → 48 / 80 / 0 |

* **Rosevault** gained staggered shutters. Amber seats 3 and 7 each faced seven opponents at spawn. Now all 64 starting pairs are screened. The original deck remains in place.
* **Breakwater** has a central crossing on a new axis. Median approach lengths changed from 24.5 and 13.5 m to 16.5 m for both teams. Amber seat 3 still faces five opponents.
* **Rime Ferry** has a narrower crossing farther along the waterfront. The median distance gap dropped from 11.75 to 2.25 m. Amber still reached the deck first in 80 of 128 races.

[Results for 384 races in each build](races.json) · [Server test](../../../qa/BotNavigationChecks/OpeningRaces.cs)

## Coverage by sector

The deck finish follows the setting. Timber boards, copper channels, metal plates, rail beds and frost carry different edge markings and wear. The ramp follows the movement plane. A tapered foot and buried skirt close gaps over sunken paving. Foundations and loose fragments follow the original ground.

Across 1,536 starting pairs, 200 now have a direct shot, down from 218 in the previous release and 623 before the first overhaul. The table counts the new solids in the overlay, opposing pairs with a direct shot out of 64, and the largest number of opponents visible from any single spawn. Route lengths show median reversible travel to the deck centre in metres. The gap is a reason to investigate the approaches. It does not predict a match outcome.

| Paired view | Finish | Cover | Pairs | Most exposed seat | Cyan m | Amber m | Gap m |
|---|---|---:|---:|---:|---:|---:|---:|
| [Switchyard](crossing-01.jpg) | Rail bed | 4 | 14 | 4 | 15.25 | 15.25 | 0 |
| [Parallax](crossing-02.jpg) | Frost | 2 | 11 | 2 | 20.5 | 23.5 | 3 |
| [Breakwater](crossing-03.jpg) | Copper | 2 | 20 | 5 | 16.5 | 16.5 | 0 |
| [Kiln Arcade](crossing-04.jpg) | Steel | 2 | 9 | 2 | 35.5 | 35.5 | 0 |
| [Rain Gardens](crossing-05.jpg) | Timber | 5 | 7 | 4 | 44.5 | 44.5 | 0 |
| [Salt Archive](crossing-06.jpg) | Steel | 5 | 22 | 4 | 26 | 25 | 1 |
| [Tideglass Works](crossing-07.jpg) | Copper | 2 | 8 | 7 | 45 | 45 | 0 |
| [Reedline Conservatory](crossing-08.jpg) | Timber | 2 | 11 | 6 | 46 | 34 | 12 |
| [Opal Viaduct](crossing-09.jpg) | Rail bed | 2 | 11 | 2 | 39.5 | 40.5 | 1 |
| [Cinder Library](crossing-10.jpg) | Rail bed | 4 | 3 | 3 | 27.5 | 30.5 | 3 |
| [Saffron Tideworks](crossing-11.jpg) | Copper | 4 | 5 | 3 | 24 | 32 | 8 |
| [Cloudbell Conservatory](crossing-12.jpg) | Timber | 2 | 8 | 3 | 43.5 | 42.5 | 1 |
| [Kestrel Cableway](crossing-13.jpg) | Frost | 5 | 7 | 5 | 31 | 30 | 1 |
| [Spindle Quay](crossing-14.jpg) | Rail bed | 2 | 0 | 0 | 31 | 41 | 10 |
| [Coalclay](crossing-15.jpg) | Frost | 2 | 0 | 0 | 52 | 49.25 | 2.75 |
| [Cerulean Lift](crossing-16.jpg) | Rail bed | 2 | 0 | 0 | 37 | 46.1 | 9.1 |
| [Dyer’s Cut](crossing-17.jpg) | Steel | 2 | 7 | 3 | 43.5 | 49.5 | 6 |
| [Ink Junction](crossing-18.jpg) | Rail bed | 2 | 12 | 3 | 29.5 | 25.5 | 4 |
| [Frostwheel](crossing-19.jpg) | Frost | 2 | 0 | 0 | 27 | 37.5 | 10.5 |
| [Resonance](crossing-20.jpg) | Steel | 5 | 11 | 4 | 22 | 24.5 | 2.5 |
| [Glaze Circuit](crossing-21.jpg) | Timber | 5 | 24 | 6 | 46 | 46.5 | 0.5 |
| [Rime Ferry](crossing-22.jpg) | Frost | 2 | 0 | 0 | 13.27 | 15.52 | 2.25 |
| [Coil Market](crossing-23.jpg) | Rail bed | 4 | 10 | 4 | 26.5 | 27 | 0.5 |
| [Rosevault](crossing-24.jpg) | Rail bed | 9 | 0 | 0 | 21.75 | 24.25 | 2.5 |

[Per-seat data](balance.json) · [Deck elevations, approach poses and 72 movement checks](crossings.json) · [Movement test](../../../qa/frontline_crossings_check.py)

## Play and rendering checks

* Both teams reached both ramps, cover and a ground bypass in every sector. Across the 384 starts, the bot suite completed 2,368 trips with a maximum target offset of 0.328 m. It also checked 96 deck rays, 22 geometry cases and 31 real-time rooms. The room summary is in `candidateBotGameplay` in [the race report](races.json).
* Walking, running and crouching crossed all 24 decks. Each sample checked collision, rendered height and support. The 19 established guided walks retained all 7,387 camera frames. District routes, house access, direct world links, journal search and landmark returns passed.
* On [desktop](tour-1120.json) and [portrait touch](tour-320.json), each tour visited all three stops and returned to its original view. [Desktop example](visit-24-1120.png) · [Portrait example](visit-24-320.png).
* [Lighting checks](lighting.json) compare two headings per sector with uncropped geometry and the cached view. [Canvas fallback](fallback.json) covers all 24. [Sound checks](audio.json) verify silence by default, separate preferences, surface sounds, softer ambience during cues and silence on returning to the waiting room. The detailed indoor audio sample covers one sheltered route.

## Moving 16-seat room

Chrome on Intel UHD 770 ran one keyboard-controlled client and 15 server bots at 800 × 450. The live column gives the High frame interval. The last three columns show p95 render time for the same recorded inputs within each run, after warm-up, with WebGL synchronization. Replay excludes presentation and networking. All values are milliseconds.

| Sector | Live High p50 / p95 | High | Balanced | Low |
|---|---:|---:|---:|---:|
| Rosevault | 16.7 / 50.1 | 54.06 | 59.30 | 13.90 |
| Breakwater | 16.7 / 16.8 | 7.10 | 6.90 | 4.43 |
| Rime Ferry | 16.7 / 16.8 | 3.10 | 3.40 | 3.30 |
| Rosevault repeat | 16.7 / 50.1 | 50.81 | 46.41 | 43.60 |

All tiers admitted the same actor IDs, submitted the same geometry counts per frame and matched static coverage at five sampled views. Visible actor pixels were confirmed on Rosevault and Breakwater. On Rime Ferry up to 14 actors entered the camera frustum but none contributed visible pixels in the five sampled views. The separate ferry check below isolates one close encounter.

Rosevault reached 195 static draw calls at p95 in the first run. The previous build also reached 195. Its live p95 varied from 16.8 to 66.7 ms across runs. Distinct matches and changing system load limit comparisons across releases. The slow frames on Rosevault warrant further profiling. These results cover one computer and three full-room routes.

[Original runs](load.json) · [Repeat in reverse build order](repeat.json) · [Capture and replay test](../../../qa/frontline_load_check.py)

### Rime Ferry cover check

The [fixed camera test](../../../qa/ferry_cover_check.py) starts five metres west of the target lane. An Amber courier walks and then crouch-walks behind the 1.85 m screen in separate runs. [Server movement](../../../qa/BotNavigationChecks/FerryCover.cs) supplies both tracks. The camera holds its heading while the server independently aims a pulse at the courier's torso on each tick. Bot sight and the targeted pulse agree throughout both runs.

All 22 sampled positions agreed on whether any character pixels were visible across High, Balanced and Low. At the open end, the walking pose contributed 7,576 pixels and the crouched pose contributed 6,948. At the covered end, both contributed zero on every tier. At the edge, a limb or equipment can remain visible when a torso shot is already blocked. The test compares the rig pass at fixed poses and omits nameplates. It covers this screen and one character model. It cannot reconstruct why each actor in the earlier random match was outside the visible image.

[Walking pair](ferry-walk.jpg) · [Crouching pair](ferry-crouch.jpg) · [Per-pose results](ferry.json)
