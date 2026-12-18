# ARDA · Signal works

Open [All 24](index.html#sector-01) to compare the original game (`568ef29`) with this release. Both frames in each pair use the same ground position, heading, field of view and 800 × 450 game canvas. The arrows cycle through the sectors. The three named tabs compare the last release (`5f637d1`) with this one at street level, at the landmark, inside and on the way to the crossing. Use **Explore world → Visit front line → Visit crossing** in the local game.

## Three places to look

* [Ink Junction](index.html#press) · A suspended transmitter rises through two stripped storeys. A nearby printer has adapted its colours for a warning poster. Look for the [three proofs](detail-ink-junction.jpg) on the workshop wall and the same wing on the [four new cabinets](street-ink-junction.jpg). These interrupt all twelve direct opening shots. Players retain the press floor and book exchange routes.
* [Resonance](index.html#radio) · A machine receiver sits among copper horns on the [kiosk roof](landmark-resonance.jpg). Three [analogue meters and jumper leads](detail-resonance.jpg) fit below the old radio. Three new speaker cases screen ten of eleven opposing pairs. The two first seats can still see each other down the historic path to the radio terrace. The cases and horn array are silent.
* [Cerulean Lift](index.html#lift) · A striped awning and an idle winding wheel identify the [market clinic](landmark-cerulean-lift.jpg). The old ceramic boat mural remains in place. Medical packs and drawers now fill the [serving counter](detail-cerulean-lift.jpg). Blue diamonds follow the incline to a deck moved 2.08 m without changing its footprint, slope or height.

The [60 Hz races](races.json) pair all eight seats against all eight opponents twice, exchanging sides. Each run ends when both arrive. Contact means the first clear aimed line during movement. Arrival means stepping onto the flat deck. The runs deal no damage.

| Sector | Open pairs | Most opponents visible from one start | Median first contact, s | First on deck, Cyan / Amber |
|---|---:|---:|---:|---:|
| Ink Junction | 12 → 0 | 3 → 0 | 4.833 → 5.150 | 65 / 63 → 63 / 65 |
| Resonance | 11 → 1 | 4 → 1 | 1.800 → 2.175 | 72 / 56 → 63 / 65 |
| Cerulean Lift | 0 → 0 | 0 → 0 | 2.550 → 2.558 | 79 / 49 → 63 / 65 |

At Cerulean Lift a separate test takes each of the 16 seats within 4 cm of the deck centre. Median distances for Cyan and Amber changed from 35.874 / 45.325 m to 38.728 / 44.683 m. Median times went from 13.275 / 14.142 s to 14.867 / 14.542 s. The time gap fell from 0.867 to 0.325 s, with Cyan now slower despite a shorter route. Both teams take longer. The three short bot sessions exercised devices but recorded no points. Human match outcomes remain unknown.

## Sector review

The first link in each row shows the [original and current street views](webgl.json). The second opens the [crossing comparison](crossings.json) against the last release. Pairs are direct standing shots out of 64, from the [original baseline](../frontlines/balance.json) to the [current layout](balance.json). Peak is the largest number visible to one seat. Median grid path lengths in metres are estimates for comparing starts. The races above use actual movement. Vertex savings compare both renderers on identical current geometry.

| Street | Crossing | Human and machine activity | Pairs | Peak | Cyan / Amber m | Vertices saved |
|---|---|---|---:|---:|---:|---:|
| [Switchyard](sector-01.jpg) | [View](crossing-01.jpg) | The last evacuation cab stalled under the transfer crane. A fabrication press is stripping the line. | 40 → 4 | 2 | 15.25 / 15.25 | 49,620 |
| [Parallax](sector-02.jpg) | [View](crossing-02.jpg) | A splinted field antenna still reaches the big receiver between sweeps of the optical array. | 16 → 11 | 2 | 20.5 / 23.5 | 12,864 |
| [Breakwater](sector-03.jpg) | [View](crossing-03.jpg) | Water crews tapped an idle tug. The machines kept its charge bank. | 33 → 4 | 2 | 17.5 / 16.5 | 23,424 |
| [Kiln Arcade](sector-04.jpg) | [View](crossing-04.jpg) | Bandages and splints arrived with the last shift. The furnaces now cast spare limbs. | 10 → 9 | 2 | 35.5 / 35.5 | 16,422 |
| [Rain Gardens](sector-05.jpg) | [View](crossing-05.jpg) | The seed bank is hidden under tarps. A survey head tracks the growing beds. | 18 → 7 | 4 | 44.5 / 44.5 | 24,594 |
| [Salt Archive](sector-06.jpg) | [View](crossing-06.jpg) | A broken transmitter guards the record caches. The archive feeds a stolen battery stack. | 64 → 0 | 0 | 26 / 25 | 20,928 |
| [Tideglass Works](sector-07.jpg) | [View](crossing-07.jpg) | A hand pump keeps the float crew supplied while the machines dismantle the gates. | 14 → 0 | 0 | 41.75 / 45.75 | 4,608 |
| [Reedline Conservatory](sector-08.jpg) | [View](crossing-08.jpg) | A portable nursery shelters cuttings from a blackout in the propagation hall. | 13 → 0 | 0 | 43 / 42.5 | 23,034 |
| [Opal Viaduct](sector-09.jpg) | [View](crossing-09.jpg) | An abandoned survey van marks the safe pier below a span watched by a sentry. | 12 → 11 | 2 | 39.5 / 40.5 | 39,168 |
| [Cinder Library](sector-10.jpg) | [View](crossing-10.jpg) | A paperback rescue crew patched into a damaged mast. The relay scrambles their signal. | 27 → 3 | 3 | 27.5 / 30.5 | 13,272 |
| [Saffron Tideworks](sector-11.jpg) | [View](crossing-11.jpg) | A field clinic serves the loading crew. The stranded hoist still powers a charger. | 64 → 5 | 3 | 24 / 32 | 47,112 |
| [Cloudbell Conservatory](sector-12.jpg) | [View](crossing-12.jpg) | Water ration tanks stand below the glass crown. A relay has taken over climate control. | 13 → 8 | 3 | 43.5 / 42.5 | 28,410 |
| [Kestrel Cableway](sector-13.jpg) | [View](crossing-13.jpg) | A rescue beacon points to the stalled gondola. The cable terminus has an autonomous lookout. | 64 → 0 | 0 | 31 / 30 | 18,354 |
| [Spindle Quay](sector-14.jpg) | [View](crossing-14.jpg) | The sail loft runs a fresh water point below a hijacked dock radio. | 0 → 0 | 0 | 38.35 / 38.35 | 73,386 |
| [Coalclay](sector-15.jpg) | [View](crossing-15.jpg) | A pottery truck was left in the cold when a charge bank cut power to the kilns. | 0 → 0 | 0 | 52 / 49.25 | 61,032 |
| [Cerulean Lift](sector-16.jpg) | [View](crossing-16.jpg) | The lift queue became a triage lane after a repeater locked the cable controls. | 0 → 0 | 0 | 40.28 / 45.38 | 15,744 |
| [Dyer’s Cut](sector-17.jpg) | [View](crossing-17.jpg) | Dyers hid drinking water from the scanning towers beside a dormant wash line. | 8 → 7 | 3 | 43.5 / 49.5 | 19,128 |
| [Ink Junction](sector-18.jpg) | [View](crossing-18.jpg) | A press van carried the final printed warning before the broadcast takeover. | 30 → 0 | 0 | 29.5 / 25.5 | 24,960 |
| [Frostwheel](sector-19.jpg) | [View](crossing-19.jpg) | A first aid post faces a wheel press repurposed to stamp out chassis parts. | 0 → 0 | 0 | 30.25 / 34.75 | 65,055 |
| [Resonance](sector-20.jpg) | [View](crossing-20.jpg) | Musicians rebuilt a shortwave link. The machines answer every broadcast with a carrier tone. | 35 → 1 | 1 | 24 / 27.5 | 52,440 |
| [Glaze Circuit](sector-21.jpg) | [View](crossing-21.jpg) | Survivors reclaimed ceramic trays for seedlings while the assembly arms took over firing. | 34 → 0 | 0 | 46 / 46.5 | 41,232 |
| [Rime Ferry](sector-22.jpg) | [View](crossing-22.jpg) | An insulated nursery waits for a ferry. The automated sluice no longer opens. | 0 → 0 | 0 | 13.27 / 15.52 | 34,068 |
| [Coil Market](sector-23.jpg) | [View](crossing-23.jpg) | A courier truck sits beneath a rail crane. The sentry checks every delivery. | 64 → 10 | 4 | 26.5 / 27 | 54,552 |
| [Rosevault](sector-24.jpg) | [View](crossing-24.jpg) | Station staff rewired a clock relay to call for help. A foundry arm now sorts the salvage. | 64 → 0 | 0 | 21.75 / 24.25 | 48,678 |

Across all 1,536 opposing pairs the count fell from 623 originally to 102 in the last release and 80 now. All 97 previous solids remain. Seven additions bring the total to 104. Parallax and Opal Viaduct still have eleven open pairs each. Coil Market and Rain Gardens each expose one or more seats to four opponents. Saffron Tideworks has the widest median grid gap at 8 m.

## Play and collision

* [Routes](routes.json) cover all 384 starting positions, both approaches, both ramps, the platform and ground return on 24 sectors. Switchyard also passed 34 rail returns. The sealed build passed 224 place checks, 13 residential checks and 19 guided walks with 63 stops. All [18 changed-sector walk directions](paths.json) reproduced 15,212 frames of the earlier movement, including the instrument maker’s continuations.
* [Navigation and bot rooms](races.json) covered 2,368 server trips, 31 rooms, 96 rays through real decks and 22 pulse geometry cases without a failure. The largest target offset was 0.328 m. Scripted coverage cannot rule out every multiplayer edge case.
* [Landmark checks](landmarks.json) reject obstructed camera positions, detached interior fittings and architectural details in the walking lanes. The clinic canopy clears 3.2 m. Wall and counter trim can project up to 11.1 cm. Each crossing passed forward movement in three stances. [Desktop](tour-1120.json) and [touch](tour-320.json) each visited 72 stops and restored the original camera and zoom.
* [Sound](audio.json) keeps ambience and footsteps off on first launch. Each setting persists independently. Stereo turns, surface changes, room transitions, cue ducking, mute and hidden-tab cutoff passed. Existing journal names, signs and route IDs remain for compatibility.

## Rendering

The renderer now projects each batch’s bounding box directly onto each side plane. This excludes geometry that could never intersect the view. It leaves batching thresholds unchanged. In [480 static frames](static.json) on the same final geometry the old and new renderers agreed on every pixel at 480 × 270, including the forced path without multi-draw. Submitted vertices fell in every sector, from 25,771,314 to 24,959,229 overall (3.15%). API calls went from 8,204 to 8,043. Ranges fell from 17,474 to 16,829 in total but rose in three sectors. All 139,152 floor samples matched. [Lighting](lighting.json) and the [software renderer](fallback.json) passed across all 24 sectors.

Two of five test poses per sector used to omit camera height. This could invalidate 192 of the 480 earlier comparisons. This run resolves missing heights from the floor, rejects nonfinite poses and requires actual static coverage. Four deck directions now face a visible structure because the old 3× crop looked beyond the map. [Both publications were resampled](views.json) with the corrected cameras. At their own tour positions the complete builds went from 25,172,328 to 24,959,229 vertices. Added detail still costs 151,560 vertices at Ink Junction, 287,220 at Resonance and 67,062 at Cerulean Lift across their respective 20 views. The last figure includes a change in camera position.

### Spindle Quay

The [16-seat replay](performance.json) uses a single recorded route at 800 × 450 on Intel UHD 770. The 20 fixed views dropped from 1,246,497 to 1,173,111 vertices, from 497 to 478 submissions and from 1,155 to 1,075 ranges. All 73,386 removed vertices belonged to triangles wholly outside a frustum plane. The count of potentially visible vertices stayed at 735,054.

An initial replay began before decoded roof tiles were installed. The harness now waits for image load handlers and verifies the material digest. Two passes per edition and detail level matched actor IDs at every frame. World pixels, static pixels and both actor masks matched at all 12 sampled views per level.

Across 140 measured timestamps, the 95th percentile of paired median render times changed from 1.05 to 0.97 ms on High, 0.90 to 1.15 ms on Balanced and 0.75 to 0.81 ms on Low. These synchronized measurements exclude display pacing. Reduced vertex counts did not produce a consistent timing improvement. Other GPUs, long multiplayer sessions and the two earlier [Parallax spikes](../relay/diagnostic.json) still need testing.

[Opening races](../../../qa/BotNavigationChecks/OpeningRaces.cs) · [Authored walks](../../../work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs) · [Camera checks](../../../qa/frontline_static_check.py) · [Landmarks](../../../qa/frontline_landmarks_check.py) · [Replay](../../../qa/frontline_replay_check.py) · [Range audit](../../../qa/frontline_range_probe.js)
