# Opening sightlines and the Frostwheel crossing

[Open the comparison](index.html) · [Previous release](../approaches/README.md) · [First pass through all 24 sectors](../frontlines/README.md)

Select **Street**, **Roofline** or **Crossing** in the offline gallery. Its two tables link to paired approach photographs for all 24 sectors and show the route and rendering results for each. Every pair uses the same camera on the previous publication (`b444091`) and this build. The new art and collision changes in this release focus on three sectors.

## What changed on foot

| Sector | Direct starting pairs out of 64 | Most opponents visible from one start | Median first sight | First on deck, Cyan / Amber / ties |
|---|---:|---:|---:|---:|
| [Glaze Circuit](index.html#glaze) | 24 → 0 | 6 → 0 | 0.683 → 1.067 s | 69 / 56 / 3 → 66 / 59 / 3 |
| [Salt Archive](index.html#salt) | 22 → 0 | 4 → 0 | 0.550 → 2.242 s | 56 / 71 / 1 → 59 / 68 / 1 |
| [Frostwheel](index.html#frost) | 0 → 0 | 0 → 0 | 5.433 → 5.192 s | 128 / 0 / 0 → 62 / 66 / 0 |

* **Glaze Circuit** has two extra kiln doors in the opening lane. Reclaimed ceramic tiles frame circular vents. A broken rail and unequal flues mark the firing plant above the timber arcade. [Street](street-glaze-circuit.jpg) · [Roof](roof-glaze-circuit.jpg)
* **Salt Archive** has four additional banks of machine drawers. The illuminated controls face the approaches. Three missing panels expose the receiver frame above the archive. [Street](street-salt-archive.jpg) · [Roof](roof-salt-archive.jpg)
* **Frostwheel** has a narrower, repositioned 1.4 m high crossing. The first-aid markings on the deck and the salvaged wheel above the market connect the route to the old field hospital. [Street](street-frostwheel.jpg) · [Roof](roof-frostwheel.jpg)

In [384 races per build](races.json), each opposing pair walked twice with sides swapped at 60 Hz. First sight requires a clear torso shot. Entry requires feet on the raised flat. Frostwheel’s median entry times changed from 5.775 / 9.183 s to 7.433 / 7.667 s. In separate solo trials to within 4 cm of the exact centre, Cyan and Amber went from 6.450 / 9.667 s to 8.525 / 8.242 s. The absolute time gap fell from 3.217 s to 0.283 s. Amber’s median path remains 5.372 m longer, down from 10.490 m. The [gallery distances](balance.json) use the route checker’s own path to the centre. They differ from measured foot travel.

The new screens bring the cover count to 93. Across all sectors, 119 of 1,536 opposing pairs still have direct sight at spawn, down from 165. Switchyard has the most open pairs at 14. A single Kestrel Cableway seat can see five opponents. The trials measure route access and opening timing without damage. Human win rates and long-session camping patterns remain unmeasured.

## Rendering across 24 sectors

Where the browser supports `WEBGL_multi_draw`, one WebGL call can submit several visible triangle ranges with the same surface settings. The renderer maintains triangle order and skips more hidden geometry between ranges. It also reuses the buffer for foot shadows and other effects. Browsers without the extension retain the previous static draw path.

| Work across 480 views of the same final geometry | Previous renderer | Multi-draw enabled | Extension disabled |
|---|---:|---:|---:|
| Static WebGL submissions | 12,815 | 8,106 | 12,815 |
| Triangle ranges | 12,815 | 17,151 | 12,815 |
| Static vertices | 30,045,795 | 24,471,267 | 30,045,795 |

[Static tests](static.json) cover five camera poses per sector at three settings and with 3× magnification on High. Both paths matched the reference pixel for pixel at 480 × 270. The floor tests matched at 139,152 points. All 24 sectors reduced submissions with the extension, including the 11 that regressed in the previous comparison. The total reductions were 36.7% in calls and 18.6% in vertices. The driver still processes the individual ranges.

## Parallax under load

Parallax had the largest proportional increase in submissions in the previous release. The same 20 views now take 132 calls, down from 181. The [paired replay](performance.json) uses a single 49.86 m route with one host and 15 bots over 8.67 s. At 800 × 450 each tier ran six paired repetitions with 92 measured timestamps after warmup. The test alternated builds in 12-frame blocks and timed a fixed control scene around each pair.

| Setting | Median ms | Pooled p95 ms | p95 of per-timestamp medians, ms |
|---|---:|---:|---:|
| High | 1.30 → 0.80 | 6.04 → 6.00 | 3.18 → 3.56 |
| Balanced | 1.70 → 1.20 | 6.69 → 5.60 | 6.47 → 6.58 |
| Low | 1.70 → 1.10 | 6.34 → 5.20 | 3.12 → 4.44 |

The pooled columns include every timed frame. The last column first takes the median across six repeats for each identical instant of movement. Median rendering time fell at each setting. The slowest repeated viewpoints still need attention. On Low the [matched samples](timestamps.json) at 7.50 s and 8.42 s rose from 2.75 to 4.60 ms and 9.50 to 12.50 ms respectively. The replay ran on Intel UHD 770. Twelve sampled images per setting had matching world colour, static coverage and actor silhouettes with and without depth. Actor identifiers agreed at every timestamp. The elapsed times cover rendering through WebGL completion on this machine. They exclude the rest of the client and display pacing. Other maps and devices can respond differently.

## Access and regression checks

* All 384 starts had access to the deck. Both teams could use the ramps and the ground bypass. The [server tests](races.json) completed 2,368 navigation trips, 31 live bot rooms, 96 deck sight tests and 22 geometry cases with zero failures. The largest target miss was 0.328 m. The short Glaze Circuit room sample recorded no bot device use.
* [Six landmark views](landmarks.json) check the fitted bounds of 12 screens and the roof silhouettes. [Eight distinct authored paths](paths.json) match the earlier movement over 10,238 frames in both directions. The main market route also has a named alias and is counted once. The 19 guided walks kept 7,387 matching frames. The place and housing checks covered 224 traversals and 13 residential cases.
* [Crossings](crossings.json) passed all 72 walking, sprinting and crouching traversals. [Desktop](tour-1120.json) and [portrait touch](tour-320.json) each visited 72 stops and restored the camera and zoom. The [lighting](lighting.json) and [Canvas fallback](fallback.json) tests ran on all 24 sectors.
* [Audio](audio.json) keeps the ambient bed and personal footsteps off by default. The check covers the waiting room, independent preferences, indoor return, stereo, cue ducking and mute.

[Landmark test](../../../qa/frontline_landmarks_check.py) · [Route comparison](../../../work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs) · [Server races](../../../qa/BotNavigationChecks/OpeningRaces.cs) · [Static comparison](../../../qa/frontline_static_check.py) · [Moving replay](../../../qa/frontline_replay_check.py)
