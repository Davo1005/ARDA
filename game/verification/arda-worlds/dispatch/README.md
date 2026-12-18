# ARDA · Dispatch routes

[Browse the four updated sectors](index.html) or [compare all 24](index.html#sector-01). In the game choose **Explore world → Visit front line → Visit crossing**. The field tour preserves the original return point, camera and zoom. All new locations use fictional names. Historic journal entries and old links still work.

## Four places to look

* **[Coil Market](index.html#courier)** · The [courier truck](vehicle-coil-market.jpg) has a half-open shutter, a rack of parcels and a seal echoed above gate 07. A [manifest](detail-coil-market.jpg) hangs from the west pillar below the scanners. Three more banks of lockers reduce the two worst Cyan starts from four direct opponents each to two and zero. The two remaining lines follow the market thoroughfare.
* **[Parallax](index.html#array)** · A hand-spliced aerial and a wind sock on the service roof face the [seven-segment receiver](landmark-parallax.jpg). A [spectrum comparator](detail-parallax.jpg) sits beside the door. Four transport cases interrupt all eleven opening shots. Both teams retain the original views of the dome entrances.
* **[Opal Viaduct](index.html#pier)** · Find the levelling staffs and padded instrument case on the [field laboratory](vehicle-opal-viaduct.jpg). A powered iris overlooks the gable. The crew left a [section drawing](detail-opal-viaduct.jpg) beside the door and five survey targets at the approaches. The only remaining opening shot runs down the bridge passage.
* **[Saffron Tideworks](index.html#tide)** · A damaged [scoop wheel](landmark-saffron-tideworks.jpg) feeds twin cables into the relay. The [tide gauge](detail-saffron-tideworks.jpg) and salt-stained boards repeat the ramp colours. The deck moved 3.63 m and rotated 90° with the same height, slope and footprint dimensions. Both ramps still allow a ground bypass.

## Movement and balance

The [three approach trials](races.json) and the [tideworks trial](saffron.json) use the server DLL of each publication. The simulator pairs all eight seats against all eight opponents twice, exchanging teams, at 60 Hz. Contact measures the first clear server shot between two moving players. The first player standing on the flat deck wins the race. These runs deal no damage.

| Sector | Direct pairs | Peak opponents | Median first sight, s | Prior first entries C / A / tie | Current C / A / tie |
|---|---:|---:|---:|---:|---:|
| Coil Market | 10 → 2 | 4 → 2 | 1.842 → 2.758 | 85 / 43 / 0 | 64 / 64 / 0 |
| Parallax | 11 → 0 | 2 → 0 | 3.658 → 4.867 | 62 / 66 / 0 | 63 / 65 / 0 |
| Opal Viaduct | 11 → 1 | 2 → 1 | 4.092 → 4.567 | 76 / 52 / 0 | 64 / 64 / 0 |
| Saffron Tideworks | 5 → 2 | 3 → 2 | 2.100 → 2.100 | 92 / 35 / 1 | 61 / 67 / 0 |

At Saffron Tideworks, a separate trial moved all 16 seats to within 4 cm of the same centre point. Cyan and Amber median times went from 8.608 / 11.125 s to 10.342 / 10.292 s. The gap narrowed from 2.517 to 0.050 s. Median paths went from 23.452 / 31.740 m to 28.697 / 26.588 m. Amber now has the shorter path. The median gap to **first flat entry** remains 0.867 s, down from 2.242 s. Human win rates remain unknown.

## All 24 sectors

The street images show the original release (`568ef29`) alongside today's build. The crossing images compare the previous release (`068f69c`) with this one at the same pose. All pairs use native 800 × 450 frames. Open pairs compare the [original](../frontlines/balance.json) and [current](balance.json) starting positions out of 64 possible combinations. Peak is the highest exposure from one seat. Median grid lengths to the centre give estimates for each side. The last column measures extra vertices submitted over 20 fixed views at today's camera positions.

| Street | Crossing | Field notes | Open pairs | Peak | Cyan / Amber m | Added vertices |
|---|---|---|---:|---:|---:|---:|
| [Switchyard](sector-01.jpg) | [View](crossing-01.jpg) | The last evacuation cab stalled under the transfer crane. A fabrication press is stripping the line. | 40 → 4 | 2 | 15.25 / 15.25 | 0 |
| [Parallax](sector-02.jpg) | [View](crossing-02.jpg) | A splinted field antenna still reaches the big receiver between sweeps of the optical array. | 16 → 0 | 0 | 20.5 / 23.5 | 116,010 |
| [Breakwater](sector-03.jpg) | [View](crossing-03.jpg) | Water crews tapped an idle tug. The machines kept its charge bank. | 33 → 4 | 2 | 17.5 / 16.5 | 0 |
| [Kiln Arcade](sector-04.jpg) | [View](crossing-04.jpg) | Bandages and splints arrived with the last shift. The furnaces now cast spare limbs. | 10 → 9 | 2 | 35.5 / 35.5 | 0 |
| [Rain Gardens](sector-05.jpg) | [View](crossing-05.jpg) | The seed bank is hidden under tarps. A survey head tracks the growing beds. | 18 → 7 | 4 | 44.5 / 44.5 | 0 |
| [Salt Archive](sector-06.jpg) | [View](crossing-06.jpg) | A broken transmitter guards the record caches. The archive feeds a stolen battery stack. | 64 → 0 | 0 | 26 / 25 | 0 |
| [Tideglass Works](sector-07.jpg) | [View](crossing-07.jpg) | A hand pump keeps the float crew supplied while the machines dismantle the gates. | 14 → 0 | 0 | 41.75 / 45.75 | 0 |
| [Reedline Conservatory](sector-08.jpg) | [View](crossing-08.jpg) | A portable nursery shelters cuttings from a blackout in the propagation hall. | 13 → 0 | 0 | 43 / 42.5 | 0 |
| [Opal Viaduct](sector-09.jpg) | [View](crossing-09.jpg) | An abandoned survey van marks the safe pier below a span watched by a sentry. | 12 → 1 | 1 | 39.5 / 40.5 | 98,946 |
| [Cinder Library](sector-10.jpg) | [View](crossing-10.jpg) | A paperback rescue crew patched into a damaged mast. The relay scrambles their signal. | 27 → 3 | 3 | 27.5 / 30.5 | 0 |
| [Saffron Tideworks](sector-11.jpg) | [View](crossing-11.jpg) | A field clinic serves the loading crew. The stranded hoist still powers a charger. | 64 → 2 | 2 | 28.78 / 27.78 | 34,848 |
| [Cloudbell Conservatory](sector-12.jpg) | [View](crossing-12.jpg) | Water ration tanks stand below the glass crown. A relay has taken over climate control. | 13 → 8 | 3 | 43.5 / 42.5 | 0 |
| [Kestrel Cableway](sector-13.jpg) | [View](crossing-13.jpg) | A rescue beacon points to the stalled gondola. The cable terminus has an autonomous lookout. | 64 → 0 | 0 | 31 / 30 | 0 |
| [Spindle Quay](sector-14.jpg) | [View](crossing-14.jpg) | The sail loft runs a fresh water point below a hijacked dock radio. | 0 → 0 | 0 | 38.35 / 38.35 | 0 |
| [Coalclay](sector-15.jpg) | [View](crossing-15.jpg) | A pottery truck was left in the cold when a charge bank cut power to the kilns. | 0 → 0 | 0 | 52 / 49.25 | 0 |
| [Cerulean Lift](sector-16.jpg) | [View](crossing-16.jpg) | The lift queue became a triage lane after a repeater locked the cable controls. | 0 → 0 | 0 | 40.28 / 45.38 | 0 |
| [Dyer’s Cut](sector-17.jpg) | [View](crossing-17.jpg) | Dyers hid drinking water from the scanning towers beside a dormant wash line. | 8 → 7 | 3 | 43.5 / 49.5 | 0 |
| [Ink Junction](sector-18.jpg) | [View](crossing-18.jpg) | A press van carried the final printed warning before the broadcast takeover. | 30 → 0 | 0 | 29.5 / 25.5 | 0 |
| [Frostwheel](sector-19.jpg) | [View](crossing-19.jpg) | A first aid post faces a wheel press repurposed to stamp out chassis parts. | 0 → 0 | 0 | 30.25 / 34.75 | 0 |
| [Resonance](sector-20.jpg) | [View](crossing-20.jpg) | Musicians rebuilt a shortwave link. The machines answer every broadcast with a carrier tone. | 35 → 1 | 1 | 24 / 27.5 | 0 |
| [Glaze Circuit](sector-21.jpg) | [View](crossing-21.jpg) | Survivors reclaimed ceramic trays for seedlings while the assembly arms took over firing. | 34 → 0 | 0 | 46 / 46.5 | 0 |
| [Rime Ferry](sector-22.jpg) | [View](crossing-22.jpg) | An insulated nursery waits for a ferry. The automated sluice no longer opens. | 0 → 0 | 0 | 13.27 / 15.52 | 0 |
| [Coil Market](sector-23.jpg) | [View](crossing-23.jpg) | A courier truck sits beneath a rail crane. The sentry checks every delivery. | 64 → 2 | 2 | 26.5 / 27 | 183,528 |
| [Rosevault](sector-24.jpg) | [View](crossing-24.jpg) | Station staff rewired a clock relay to call for help. A foundry arm now sorts the salvage. | 64 → 0 | 0 | 21.75 / 24.25 | 0 |

Of 1,536 pairs, 48 still allow a direct opening shot, down from 80 in the previous version and 623 originally. Kiln Arcade has nine and Cloudbell Conservatory has eight. Rain Gardens includes a slot visible to four opponents. Dyer’s Cut has the largest remaining median grid gap at 6 m.

## Verification and limits

* [Routes](routes.json) cover all 384 starting positions, 116 cover structures, both ramp directions, ground returns and 34 rail trips. [Independent access checks](access.json) ran 96 out-and-back trips using server movement. All previously clear dome-door samples remained clear, 19 south and 16 north. The [48 directed walks](paths.json) matched the prior build for all 40,284 camera frames. The suite also passed 224 place checks, 13 residential checks and 19 guides with 63 stops.
* The [server report](races.json) records 2,368 navigation trips, 31 short bot rooms, 96 actual deck rays and 22 geometry fixtures without a failure. The largest target offset was 0.328 m. The two race files reference the same navigation run. These samples cannot rule out every multiplayer edge case.
* The [landmark checks](landmarks.json) cover solid alignment, world-space hardware, wall attachment and 14 pairs of close views. [Crossing tests](crossings.json) traversed all 24 platforms in three stances. [Desktop](tour-1120.json) and [touch](tour-320.json) each visited 72 stops. [Audio](audio.json) starts with ambience and footsteps off and preserves separate preferences. The new installations are silent.
* [Static rendering](static.json) matched across 480 views at 480 × 270 with and without multi-draw. All 139,152 floor samples agreed. [Lighting](lighting.json), [native WebGL](webgl.json) and [software rendering](fallback.json) passed for every sector. Only the four featured scenes changed their submitted counts.
* [Camera comparison](views.json) separates the cost of the artwork from the change in sightline. The 24 original tours submitted 24,959,229 vertices and 8,043 API calls. The final tours submitted 24,778,752 and 7,901. Most of the reduction comes from turning the tideworks deck. Holding final cameras constant, the new art and geometry add 433,332 vertices overall. These totals do not measure frame rate.
* The [previous Parallax recording](diagnostic.json) retested the original 7.50 and 8.42 s timestamps six times per draw path after waiting for material tiles. Native Low medians were 0.15 and 2.80 ms, versus 0.20 and 2.85 ms without the extension. Only the second spike persisted. Its cause remains unresolved.
* The [new 16-seat recording](performance.json) follows a separate 45.9 m route at 800 × 450. On one Intel UHD 770, actor IDs agreed at every frame and static pixels, full scene pixels and both actor masks agreed at twelve samples per tier. Across two runs per draw path, native versus fallback p95 render times were 1.23 / 0.95 ms on High, 0.95 / 0.85 ms on Balanced and 1.05 / 1.01 ms on Low using the per-timestamp medians. These synchronized timings exclude display pacing. Other hardware, long sessions and the slower tail on this route need more testing.

[Server races](../../../qa/BotNavigationChecks/OpeningRaces.cs) · [Access](../../../work/full-game/checks/CityDistrictRoutes/DispatchAccess.cs) · [Archived walks](../../../work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs) · [Fittings](../../../qa/frontline_landmarks_check.py) · [Replay](../../../qa/frontline_replay_check.py)
