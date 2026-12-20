# Glint · 24 sectors, three viewpoints each

Open **Explore world → Field journal → Sector atlas**. Choose a sector and **Front line**, **Crew** or **AI**. Slide the divider, use the arrow keys or press **Then**, **Split** and **Now**. **Visit view** places the Explore camera at the selected spot. Use **Back to my spot** in the same sector or the previous sector’s button after a trip. Escape closes the atlas. In a waiting room the other sectors are available as photographs only.

[![Opal Viaduct at the survey van](atlas/1120-opal-viaduct-front.jpg)](atlas/1120-opal-viaduct-front.jpg)

The [72 pairs](atlas.json) compare the pre-Frontlines game on 18 December (`568ef297`) with the current scenes. Each pair uses one pose, a 960 × 540 frame and a fixed clock. Glint keeps Crossgrain’s 24 map revisions. The original photographs and the current photographs together occupy 7,978,022 bytes. The game requests the first two only when the player opens the atlas. [Reproduction steps](../../../../context/TECHNICAL.md#glint-checks) include camera capture and catalogue generation.

| Check | Result |
|---|---|
| [Photographs](atlas/glint-atlas.json) | Chrome at 1120 × 800 and simulated touch at 320 × 568 decoded and verified each WebP. The halves of the Rosevault split matched the corresponding areas of [Then](atlas/1120-rosevault-then.jpg) and [Now](atlas/1120-rosevault-now.jpg). |
| [Travel](landings.json) | All 72 views landed within 5 mm of their recorded positions and faced the recorded direction. All 72 returns restored the magnified starting camera and lobby selection. [Station clock](atlas/320-station-clock.jpg) and [Span survey](atlas/1120-opal-arrival.jpg) show two live visits. |
| [Recovery](recovery.json) | With one image blocked the incomplete pair stayed hidden. Another angle worked. After 30 quick advances only the selected pair appeared. |
| [Journal](journal/receipt.json) | The added button initially pushed the first walk outside the visible panel at 320 px. A compact row restores the full [44 px touch target](journal/320-journal.png). Guided walk checks passed at 1080, 390 and 320 px. |
| [Game](release.json) | Both loopback ports matched the test build. All 1,187 packaged assets matched source and 359 selected files matched over HTTP, including all atlas images. |

## The edge at Opal Viaduct

Open the [offline magnifier](art/index.html#1) from the checkout. It shows the real 640 × 360 frames with and without a rival, their enlarged crops and a marked difference image. The [viewer test](art/gallery.json) covered 65 states at each of two widths.

At tick 342, C4’s torso shot toward A4 hits panel 27 **75.58 mm inside its edge**. Of 226 projected samples, 216 hit the screen and nine hit the trim. One sample on the weapon clears the collision box by **11.30 mm**. It contributes to WebGL pixel (323, 180). The torso stays hidden.

The [component replay](motion/glint-sight.json) and [independent geometry test](native/glint-rays.json) agree on 39 WebGL masks and 39 Canvas counts. In all 11 blocked views, 25 visible samples across 19 WebGL pixels came from carried equipment. None passed through opaque surfaces. Shadows contributed no pixels. The survey lights changed the colour of two samples. The simplified collision boxes overlap 22 of the 25 rays. The [shot decisions](poses.json) stay unchanged. Three blocked views also have recorded room trials. Both exposed controls hit in the duel and occupied room tests, with 31 and 36 WebGL pixels and 24 and 34 Canvas pixels respectively.

## Gameplay checks against Crossgrain

- [Both teams](routes.json) kept their ramps, bypasses and [cover](retained/cover.json). [286 directed walks](paths.json) retained 196,788 movement frames. [2,368 bot visits](nav.json) arrived. The ten [opening suites](races.json) repeated 3,456 races across the original pairings.
- [92,160 Opal sight tests](native/sight.json) had no new exposure, screening or position changes. [Four bot rooms](native/rooms.json) recorded 66 bot-on-bot impacts.
- [24 story returns](departures.json), [22 guided walks and their 76 stops](walks.json), and the [kite route](sky/kitewire.json) passed. [Ambience and footsteps](audio.json) start silent and respect saved preferences.
- [Static rendering](static.json) matched with and without multi-draw in all 24 sectors. [Lighting](lighting.json) and [camera workloads](views.json) passed. The [16-seat Opal replay](art-replay.json) at 800 × 450 on High preserved all actor IDs, masks and 4,320,000 checked pixels. Across three rounds the whole-frame median held at 0.90 ms. The pooled p95 rose from 3.37 to 3.67 ms. Timing varied between rounds and the renderer hashes match. Repeat on a quiet machine before drawing a causal conclusion.

Phone sizes used Chrome touch emulation. Physical phone performance and distant marker legibility remain open. The next scene review follows the [missing seed tray](atlas/1120-rain-gardens-machine.jpg) from the AI survey panel to the crew shelter.
