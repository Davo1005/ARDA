# Transfer routes

[Compare the photographs and sort all 24 sectors](index.html) · [Previous release](../sightlines/README.md) · [Original 24-sector review](../frontlines/README.md)

The local gallery opens on **Landmark**. Switch to **Street** or **Crossing** to see the same lane on both builds. Its two tables link to approach photographs for every sector. The reference publication is `f790463`. This release changes three sectors. The other 21 retain their layouts and their measured rendering workloads.

## What changed

| Sector | Direct pairs out of 64 | Most opponents visible from one start | Median first sight | First on deck, Cyan / Amber / ties |
|---|---:|---:|---:|---:|
| [Switchyard](index.html#crane) | 14 → 4 | 4 → 2 | 1.500 → 1.767 s | 64 / 63 / 1 → 64 / 63 / 1 |
| [Kestrel Cableway](index.html#cable) | 7 → 0 | 5 → 0 | 2.367 → 2.183 s | 35 / 93 / 0 → 56 / 72 / 0 |
| [Spindle Quay](index.html#cutter) | 0 → 0 | 0 → 0 | 4.817 → 5.192 s | 127 / 1 / 0 → 64 / 64 / 0 |

* **Switchyard** gained three screens. Reclaimed tram window panels protect the approaches to the transfer crane. Above the wire, a stalled gripper marks the machine side. The four direct pairs share the open centre lane. All 16 starts reached both ends of the outside rails and returned. Both centre starts also completed a straight return trip. [Track](street-switchyard.jpg) · [Crane](landmark-switchyard.jpg)
* **Kestrel Cableway** gained one insulated panel. Its buckles and wing markings identify the rescue line. Snow collects around the lower edges. A boarded cabin hangs from the winch hall above the trees. Cyan seat seven now starts screened from all five opponents. First contact during movement is 0.184 seconds earlier, and Amber still reached the deck first more often. [Panels](street-kestrel-cableway.jpg) · [Cabin](landmark-kestrel-cableway.jpg)
* **Spindle Quay** gained a timber gangway with recessed chain tracks at the new crossing. A machine receiver sits on the patrol cutter opposite the market. The sail has torn panels and the tender rack is empty. The lifted deck kept its dimensions and moved from (18, −10) to (19.75, −4.75) metres. The sail loft and market entrances remain open. [Gangway](street-spindle-quay.jpg) · [Cutter](landmark-spindle-quay.jpg)

## Access and balance

The [server trials](races.json) ran each opposing pair twice, swapping teams at 60 Hz. Each publication completed 384 trials. Contact requires an unobstructed standing torso shot. Arrival requires grounded feet on the raised flat. These trials use scripted movement without damage. Human win rates and long-session camping remain unmeasured.

At Spindle Quay the two median times to enter the flat changed from 10.033 / 14.983 s to 12.967 / 13.267 s. Separate trials sent all 16 seats to within 4 cm of the exact centre. Median time went from 10.967 / 15.567 s to 14.158 / 14.175 s, a gap of one simulation tick. Median foot travel went from 30.224 / 39.488 m to 36.878 / 36.181 m. Cyan now travels 0.697 m farther. The [route table](balance.json) uses a separate reversible path to the centre.

* Direct lines of fire fell from 119 to 102 of 1,536 starting pairs. All 93 earlier cover pieces remain, with four new pieces. The [route checks](routes.json) cover all 384 starts, both ramps, ground returns, cover and 34 full rail trips. [Landmark checks](landmarks.json) cover all nine panel bounds, six clear cameras and the positions of low fittings relative to the playable space.
* The server recorded 2,368 navigation trips, 31 live bot rooms, 96 deck rays and 22 geometry tests without failures. Maximum goal offset was 0.328 m. All three featured rooms recorded bot device use.
* [Ten directed walks](paths.json) at Kestrel and Spindle retained all 8,564 movement frames. The original 19 guided walks retained 7,387 frames. Checks also covered 224 place traversals and 13 residential cases.
* [All 24 crossings](crossings.json) passed walking, sprinting and crouching. The [desktop](tour-1120.json) and [portrait touch](tour-320.json) tours restored the camera and zoom after all 72 stops. [Lighting](lighting.json) and [Canvas fallback](fallback.json) passed on all sectors. [Audio](audio.json) verified the quiet waiting room, disabled ambient and personal footsteps on first use, independent preferences, stereo, indoor return, ducking and mute.

## Rendering and visibility

The [static comparison](static.json) checks the final geometry across 480 views at 480 × 270, including the 3× scope. Both the native and forced single-draw paths matched the reference pixels. All 139,152 floor samples agreed. The [paired camera test](views.json) renders each of the three sectors from both sets of tour positions to separate artwork from viewpoint changes. Counts below are total static vertices over 20 views per sector.

| Sector | Old build, old poses | Old build, new poses | New build, old poses | New build, new poses |
|---|---:|---:|---:|---:|
| Switchyard | 894,138 | 894,138 | 1,076,370 | 1,076,370 |
| Kestrel Cableway | 711,792 | 711,792 | 890,904 | 890,904 |
| Spindle Quay | 742,812 | 1,146,504 | 860,007 | 1,209,981 |

Moving the camera on the old Spindle scene adds 403,692 submitted vertices. At those new poses the revised scene adds another 63,477. Across 24 sectors, static submissions rose from 8,106 to 8,142 and vertices from 24,471,267 to 25,299,780. More efficient culling on the new approaches remains worth testing.

[Switchyard’s 16-seat run](switchyard.json) used one host and 15 bots. The live High camera travelled 58.88 m in 12.38 s with one respawn. Frame intervals were 17.8 ms at the median and 18.5 ms at p95. Two replays per tier preserved actor IDs across settings. Static coverage and silhouettes with and without depth matched at all 12 sampled views. The synchronized render p95 was 5.23 ms on High, 2.32 ms on Balanced and 2.55 ms on Low. These timings exclude display pacing and cover one route on one Intel UHD 770.

The [Parallax diagnostic](diagnostic.json) uses the previous sealed publication for both arms. Six Low runs replayed the earlier tape with and without multi-draw. The 101 ordered effect uploads had identical lengths and byte fingerprints. Both paths matched actor IDs and 14 sampled visibility checks. At 7.50 s and 8.42 s the medians with the extension were 2.65 and 5.50 ms, versus 2.90 and 6.20 ms without it. Both spikes persist. The cause is unresolved and multi-draw remains enabled where supported.

[Server races](../../../qa/BotNavigationChecks/OpeningRaces.cs) · [Rail routes](../../../work/full-game/checks/CityDistrictRoutes/FrontlineRoutes.cs) · [Camera and fitting checks](../../../qa/frontline_landmarks_check.py) · [View comparison](../../../qa/frontline_static_check.py) · [Replay](../../../qa/frontline_replay_check.py)
