# ARDA · Folio

[Compare the three locations](index.html) · [Browse all 24 maps](index.html#sector-01) · [Keyboard](district-hall-1120.png) · [Touch](district-hall-320.png)

Choose **Explore world → Visit front line → District view** to look beyond the first barricade. Each playable viewpoint includes a clue. **Back to route** restores the camera, magnification and previous clue. You can save a postcard from the detour. The button places the camera at player height on the map.

The album contains 84 pairs of native game frames. District and street compare the game before Frontlines (`568ef29`) with Folio. The 24 raised crossings and the 12 close comparisons use [Canopy](../canopy/README.md) (`a8159ac`) as the previous build. Within each pair both cameras share the same position and angle. The links under each map open a single comparison offline.

## Three contested routes

| Sector | Open pairs | First on deck, Cyan / Amber / tied | Median first sight | Places to inspect |
|---|---:|---|---|---|
| [Cinder Library](index.html#cinder) | 3 → 0 | 111 / 17 / 0 → 65 / 62 / 1 | 1.533 → 1.800 s | [Bookcases](street-cinder-library.jpg) · [Receiver](landmark-cinder-library.jpg) · [Bindery](building-cinder-library.jpg) · [Bookplate](detail-cinder-library.jpg) |
| [Breakwater](index.html#tug) | 4 → 1 | 65 / 61 / 2 → 63 / 63 / 2 | 1.783 → 1.867 s | [Moorings](street-breakwater.jpg) · [Tug](landmark-breakwater.jpg) · [Tank](building-breakwater.jpg) · [Gauge](detail-breakwater.jpg) |
| [Switchyard](index.html#clock) | 4 → 4 | 64 / 63 / 1 → 64 / 63 / 1 | 1.767 → 1.767 s | [Rescue van](street-switchyard.jpg) · [Clock](landmark-switchyard.jpg) · [Transfer bay](building-switchyard.jpg) · [Points](detail-switchyard.jpg) |

In Cinder Library the second shelf screens Cyan 7 from Amber 4, 6 and 8. Moving the deck from (15.5, −23) to (19.5, −24.5) kept both ramps and the ground route. In separate trials from all 16 starts, median time to the exact centre went from 7.100 / 10.600 to 8.658 / 8.617 seconds. The route lengths are now 32.868 / 31.883 metres. [Race data](races.json) includes 128 paired, side-swapped runs per featured sector per build at 60 Hz. First deck entry, exact centre travel and a human match result measure different things.

The north gangway in Breakwater connects the first seats. In Switchyard the four combinations of seats 1 and 8 face down the straight centre rail. Blocking those lines with solid cover would also block the existing routes. [Direct sight and return trips](access.json) cover both directions, all 34 rail trips and 176 doorway round trips across the library and harbour. [42 recorded walks](paths.json) matched all 19,547 movement frames.

## Play and visibility checks

* [World routes](routes.json) and [starting lines](balance.json) cover 384 starts, 128 solid structures, both ramps per deck and ground bypasses. The 1,536 opposing pairs had 623 open lines before Frontlines, 19 in Canopy and 13 now. Seventeen maps screen every opening pair. No single seat sees more than two opponents at the start.
* [Bot results](races.json) cover 2,368 navigation trips, 31 rooms, 96 deck rays and 22 device fixtures without a reported failure. [Four 90-second rooms](encounters.json) with three bots each recorded 8 and 6 bot-to-bot impacts in Cinder Library, 5 and 6 in Dyer’s Cut. First bot sight in Dyer’s Cut came at 3.336–3.337 s, yet the first impact took 19.529 s in both runs. The bots were 37.19 metres apart at first sight and 2.85 metres apart at the first impact. The sight ray has no range or aiming constraint. These two samples warrant checking the long approaches.
* [Crossings](crossings.json) cover walk, run and crouch. [Keyboard](tour-1120.json) and [touch](tour-320.json) each covered 72 stops and 72 detour returns, including a nested scenic visit and a saved Reading hall postcard. The [audio check](audio.json) covers the quiet start, explicit settings, waiting room and return from interiors.
* [Landmarks](landmarks.json), [wide views](districts.json), [streets](webgl.json), [fallback](fallback.json) and [lighting](lighting.json) record the sampled poses and map revisions. [Static comparisons](static.json) matched on 480 frames, including a 3× view. These are finite browser checks. They cannot establish win rates, guarantee all possible sightlines or predict speed on another device.

## Graphics cost

At the same five cameras, with 20 samples per sector, Cinder Library adds four submissions and 55,083 vertices. Breakwater adds 128,844 vertices, and Switchyard adds 43,524. Both keep the same call counts. [Rain Gardens](garden.json) removes 424 hidden triangles and saves 16,620 submitted vertices, recovering 12.32% of its Canopy increase. Forty sampled Rain images matched, including close-ups, and the three actor tests kept identical covered, grazing and exposed silhouettes across the three tiers. [Counts by pose](views.json) include the other 20 sectors, whose totals stayed unchanged.

[Full-room replay](performance.json) uses a 152-frame Cinder Library capture with 15 bots and one host over 12.58 seconds. We alternated the same Folio build with and without multi-draw in two passes at each quality level. Actor IDs, depth masks and the sampled scene pixels matched. Static draw calls at the 95th percentile fell from 12 to 8. Static GPU time at that percentile went from 1.17 to 1.40 ms on High, 1.38 to 1.24 ms on Balanced and 1.09 to 1.03 ms on Low. The mixed times do not establish an overall speedup.

## All 24 sectors

Open pairs compare the original game with Folio. Peak counts opponents visible to one starting seat. The distance columns are grid medians in metres for Cyan and Amber. Vertex changes compare Canopy with Folio on the same 20 views. [Reproduce the checks](../../../../context/TECHNICAL.md#folio-checks).

| District | Approach | Crossing | Field clue | Open pairs | Peak | Cyan / Amber | Vertex change |
|---|---|---|---|---:|---:|---:|---:|
| [Switchyard](district-switchyard.jpg) | [Street](sector-01.jpg) | [View](crossing-01.jpg) | The clock stopped above the centre rails. One set of semaphore arms is still up. | 40 → 4 | 2 | 15.25 / 15.25 | 43,524 |
| [Parallax](district-parallax.jpg) | [Street](sector-02.jpg) | [View](crossing-02.jpg) | The crew repaired the aerial opposite the receiver. Follow the wind sock. | 16 → 0 | 0 | 20.5 / 23.5 | 0 |
| [Breakwater](district-breakwater.jpg) | [Street](sector-03.jpg) | [View](crossing-03.jpg) | Look past the pilot landing. The hose on the tug’s stern climbs to the water tank. | 33 → 1 | 1 | 17.5 / 16.5 | 128,844 |
| [Kiln Arcade](district-kiln-arcade.jpg) | [Street](sector-04.jpg) | [View](crossing-04.jpg) | The metal hand marks the aid post below the twin firing stacks. | 10 → 2 | 2 | 35.5 / 35.5 | 0 |
| [Rain Gardens](district-rain-gardens.jpg) | [Street](sector-05.jpg) | [View](crossing-05.jpg) | A watching eye draws power from the seven leaves above the seed store. | 18 → 0 | 0 | 44.5 / 44.5 | -16,620 |
| [Salt Archive](district-salt-archive.jpg) | [Street](sector-06.jpg) | [View](crossing-06.jpg) | The transmitter above the records lost part of its rim. | 64 → 0 | 0 | 26 / 25 | 0 |
| [Tideglass Works](district-tideglass-works.jpg) | [Street](sector-07.jpg) | [View](crossing-07.jpg) | The hoist casts a round shadow beside the float hall. | 14 → 0 | 0 | 41.75 / 45.75 | 0 |
| [Reedline Conservatory](district-reedline-conservatory.jpg) | [Street](sector-08.jpg) | [View](crossing-08.jpg) | The crew left a portable seed bed outside the propagation hall. | 13 → 0 | 0 | 43 / 42.5 | 0 |
| [Opal Viaduct](district-opal-viaduct.jpg) | [Street](sector-09.jpg) | [View](crossing-09.jpg) | An iris watches the scale above the bridge survey station. | 12 → 1 | 1 | 39.5 / 40.5 | 0 |
| [Cinder Library](district-cinder-library.jpg) | [Street](sector-10.jpg) | [View](crossing-10.jpg) | Find the patched window below the receiver. The open book also marks the bindery. | 27 → 0 | 0 | 33 / 32 | 55,083 |
| [Saffron Tideworks](district-saffron-tideworks.jpg) | [Street](sector-11.jpg) | [View](crossing-11.jpg) | A missing vane interrupts the wheel above the clinic. | 64 → 2 | 2 | 28.78 / 27.78 | 0 |
| [Cloudbell Conservatory](district-cloudbell-conservatory.jpg) | [Street](sector-12.jpg) | [View](crossing-12.jpg) | The machine blower holds two of the glass petals open. | 13 → 0 | 0 | 44.12 / 48.12 | 0 |
| [Kestrel Cableway](district-kestrel-cableway.jpg) | [Street](sector-13.jpg) | [View](crossing-13.jpg) | The cabin stalled above the marked rescue barriers. | 64 → 0 | 0 | 31 / 30 | 0 |
| [Spindle Quay](district-spindle-quay.jpg) | [Street](sector-14.jpg) | [View](crossing-14.jpg) | A red stripe identifies the patrol boat beyond the quay. | 0 → 0 | 0 | 38.35 / 38.35 | 0 |
| [Coalclay](district-coalclay.jpg) | [Street](sector-15.jpg) | [View](crossing-15.jpg) | A charge bank blocks the lane beyond the potters’ tree. | 0 → 0 | 0 | 52 / 49.25 | 0 |
| [Cerulean Lift](district-cerulean-lift.jpg) | [Street](sector-16.jpg) | [View](crossing-16.jpg) | Follow the tiled ramp to the clock above the emergency lane. | 0 → 0 | 0 | 40.28 / 45.38 | 0 |
| [Dyer’s Cut](district-dyer’s-cut.jpg) | [Street](sector-17.jpg) | [View](crossing-17.jpg) | A sorter has taken the place of one strip of cloth above the gate. | 8 → 0 | 0 | 41.68 / 51.68 | 0 |
| [Ink Junction](district-ink-junction.jpg) | [Street](sector-18.jpg) | [View](crossing-18.jpg) | Compare the signal on the wall with the relay above the brick lane. | 30 → 0 | 0 | 29.5 / 25.5 | 0 |
| [Frostwheel](district-frostwheel.jpg) | [Street](sector-19.jpg) | [View](crossing-19.jpg) | The wheel above the covered market marks the old stamping hall. | 0 → 0 | 0 | 30.25 / 34.75 | 0 |
| [Resonance](district-resonance.jpg) | [Street](sector-20.jpg) | [View](crossing-20.jpg) | The horns face the lane where musicians restored their shortwave link. | 35 → 1 | 1 | 24 / 27.5 | 0 |
| [Glaze Circuit](district-glaze-circuit.jpg) | [Street](sector-21.jpg) | [View](crossing-21.jpg) | The twin furnaces stand behind the reclaimed ceramic trays. | 34 → 0 | 0 | 46 / 46.5 | 0 |
| [Rime Ferry](district-rime-ferry.jpg) | [Street](sector-22.jpg) | [View](crossing-22.jpg) | The channel leads past the insulated nursery toward the ferry. | 0 → 0 | 0 | 13.27 / 15.52 | 0 |
| [Coil Market](district-coil-market.jpg) | [Street](sector-23.jpg) | [View](crossing-23.jpg) | Look for gate 07 beneath the rail line. The couriers used the lockers nearby. | 64 → 2 | 2 | 26.5 / 27 | 0 |
| [Rosevault](district-rosevault.jpg) | [Street](sector-24.jpg) | [View](crossing-24.jpg) | The crew patched the clock circuit into the field radio under the arches. | 64 → 0 | 0 | 21.75 / 24.25 | 0 |
