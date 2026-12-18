# Capstan · 18 December 2026

In **Saffron Tideworks**, the clinic crew bolted a hand wheel onto a machine-controlled hoist. Walk around it to find the illuminated controls on the reverse. At **Kiln Arcade**, a repaired casting trolley shields the north approach without cutting across the route through the furnace yard.

Open **Explore world → Visit front line → Visit crossing → Cover view** to see the new equipment. **Back to route** restores the camera, zoom, clue and selected side. Try **Other side** to start from the opposite ramp. This short visit is available during exploration only.

[Open the offline field atlas](index.html#11) from a local checkout. Choose a map, select **Cover**, **First side**, **Other side** or **District** and drag the divider. The main photographs compare the same camera on the game before Frontlines (`568ef29`) and Capstan. **Latest changes** compares [Sill](../sill/README.md) (`315a584`) with Capstan at the winch, trolley and archive. Salt Archive is a visual control.

![The approach from the clinic side before and after the hoist was installed](latest-11.jpg)

[Clinic winch on phone](cover-saffron-tideworks-320.png) · [Casting trolley on desktop](cover-kiln-arcade-1120.png) · [Test commands](../../../../context/TECHNICAL.md#capstan-checks)

## Gameplay changes

| Check | Sill | Capstan |
|---|---:|---:|
| Cover pieces | 129 | 131 |
| Visible opposing pairs at spawn out of 1,536 | 13 | 11 |
| Sectors with all starting pairs screened | 17 | 18 |
| Saffron Tideworks first entries, Cyan / Amber | 61 / 67 | 60 / 68 |
| Saffron Tideworks median first sight | 2.100 s | 2.142 s |
| Kiln Arcade first entries, Cyan / Amber | 67 / 61 | 65 / 63 |
| Kiln Arcade median first sight including initial contacts | 5.508 s | 6.100 s |

**Clinic winch.** At (12.875, −15.25) the [1.4 × 0.7 m enclosure](../../../work/full-game/PrismYard.Server/wwwroot/assets/dispatch-yard.js) stands 1.85 m high and leaves 1.55 m to the deck edge. [All four server rays](nav.json) between Cyan seat 7 and Amber seats 3 and 5 struck it at 1.21 m. The [rendered actor checks](cover.json) also showed zero visible pixels in each direction at three levels of detail. Both positions were visible before installation.

The [128 paired runs](races.json) exchanged deck targets between each pair of opposing seats. Among all trials, 14 contacts happened later and 109 were unchanged. Five occurred earlier, by up to 0.683 s. Both formerly exposed pairs first saw one another after moving, at 2.733 and 9.833 s respectively. The centre timing gap held at 0.050 s. Amber gained one first entry. Human match results are still unmeasured.

**Casting trolley.** The [first placement](kiln.json) on the centre line obstructed a saved walk. A later offset left 1.389 m of spawn clearance against the 1.4 m minimum. A 10 cm westward correction brought it to 1.486 m. The [final trolley](../../../work/full-game/PrismYard.Server/wwwroot/assets/kiln-trolley.js) at (5.4, 22.75) leaves both starting rays open. Of [128 trials](kiln-races.json), ten saw later contact and none saw earlier contact. The timing median excluding initial contact rose from 5.750 s to 6.425 s. On both sides, cover hides crouching players and reveals part of a player at the edge. The dark panels reduce foreground contrast, which needs another art pass.

**Salt Archive.** Keeping the collector near the skyline in its original order and separating the other two banks preserves the [298 faces and shadow map](salt.json). All 135 full-size images matched across WebGL with and without multi-draw and Canvas 2D. The 20 standard views submit 960 fewer vertices with multi-draw and 23,808 fewer without it. Across 40 additional boundary views, those counts rise by 4,416 and 15,744 respectively. Across all 60 views the fallback saves 8,064 vertices while multi-draw submits 3,456 more. These counts measure geometry sent to the GPU.

## All 24 routes

[Camera checks](cover.json) verify a one-metre step from each new cover viewpoint. [Phone](tour-320.json) and [desktop](tour-1120.json) each exercised 48 cover returns from the two approaches, 72 district returns and saved postcards at the winch and trolley. [Audio](audio.json) starts with both ambience and steps disabled and remembers the player's choices.

[Both teams](routes.json) still reach cover, ramps and ground bypasses in every sector. [All 384 starts](balance.json), [128 Canopy returns](access.json), [176 doorway and 34 rail returns](pier.json) passed. [Every recorded walk](paths.json) kept its movement across 286 directed paths and 196,022 frames on 22 maps. The separate guide check covered 19 walks, 63 stops and 7,387 camera frames. The [bot run](races.json) passed 2,368 navigation trips, 31 rooms, 96 deck rays and 22 pulse geometry checks.

Both [approaches](crossings.json) passed walking, running and crouching tests for 144 trips. The table links each camera and [district](districts.json) to its 800 × 450 comparison. Changes in the last column use [20 fixed renders](views.json) per map on Sill and Capstan. All 480 [static comparisons](static.json) passed, alongside [lighting](lighting.json) and [software checks](fallback.json) across the 24 sectors. The total over 480 renders was 7,861 WebGL calls on both builds, with 25,386,213 → 25,420,503 submitted vertices.

| Sector | Cover view | First side | Other side | District | Δ vertices |
|---|---|---|---|---|---:|
| [Switchyard](index.html#1) | [Tram interlock](cover-01.jpg) | [First](crossing-01.jpg) | [Return](return-01.jpg) | [Wide view](district-switchyard.jpg) | 0 |
| [Parallax](index.html#2) | [Mirror crates](cover-02.jpg) | [First](crossing-02.jpg) | [Return](return-02.jpg) | [Wide view](district-parallax.jpg) | 0 |
| [Breakwater](index.html#3) | [Life ring locker](cover-03.jpg) | [First](crossing-03.jpg) | [Return](return-03.jpg) | [Wide view](district-breakwater.jpg) | 0 |
| [Kiln Arcade](index.html#4) | [Casting trolley](cover-04.jpg) | [First](crossing-04.jpg) | [Return](return-04.jpg) | [Wide view](district-kiln-arcade.jpg) | +15,018 |
| [Rain Gardens](index.html#5) | [Nursery trays](cover-05.jpg) | [First](crossing-05.jpg) | [Return](return-05.jpg) | [Wide view](district-rain-gardens.jpg) | 0 |
| [Salt Archive](index.html#6) | [Archive drawers](cover-06.jpg) | [First](crossing-06.jpg) | [Return](return-06.jpg) | [Wide view](district-salt-archive.jpg) | -960 |
| [Tideglass Works](index.html#7) | [Sluice wheel](cover-07.jpg) | [First](crossing-07.jpg) | [Return](return-07.jpg) | [Wide view](district-tideglass-works.jpg) | 0 |
| [Reedline Conservatory](index.html#8) | [Seed freight](cover-08.jpg) | [First](crossing-08.jpg) | [Return](return-08.jpg) | [Wide view](district-reedline-conservatory.jpg) | 0 |
| [Opal Viaduct](index.html#9) | [Survey panels](cover-09.jpg) | [First](crossing-09.jpg) | [Return](return-09.jpg) | [Wide view](district-opal-viaduct.jpg) | 0 |
| [Cinder Library](index.html#10) | [Book barricade](cover-10.jpg) | [First](crossing-10.jpg) | [Return](return-10.jpg) | [Wide view](district-cinder-library.jpg) | 0 |
| [Saffron Tideworks](index.html#11) | [Clinic winch](cover-11.jpg) | [First](crossing-11.jpg) | [Return](return-11.jpg) | [Wide view](district-saffron-tideworks.jpg) | +20,232 |
| [Cloudbell Conservatory](index.html#12) | [Pressure cabinet](cover-12.jpg) | [First](crossing-12.jpg) | [Return](return-12.jpg) | [Wide view](district-cloudbell-conservatory.jpg) | 0 |
| [Kestrel Cableway](index.html#13) | [Rescue cases](cover-13.jpg) | [First](crossing-13.jpg) | [Return](return-13.jpg) | [Wide view](district-kestrel-cableway.jpg) | 0 |
| [Spindle Quay](index.html#14) | [Harbour receiver](cover-14.jpg) | [First](crossing-14.jpg) | [Return](return-14.jpg) | [Wide view](district-spindle-quay.jpg) | 0 |
| [Coalclay](index.html#15) | [Street charger](cover-15.jpg) | [First](crossing-15.jpg) | [Return](return-15.jpg) | [Wide view](district-coalclay.jpg) | 0 |
| [Cerulean Lift](index.html#16) | [Aid chest](cover-16.jpg) | [First](crossing-16.jpg) | [Return](return-16.jpg) | [Wide view](district-cerulean-lift.jpg) | 0 |
| [Dyer’s Cut](index.html#17) | [Dyed screens](cover-17.jpg) | [First](crossing-17.jpg) | [Return](return-17.jpg) | [Wide view](district-dyer’s-cut.jpg) | 0 |
| [Ink Junction](index.html#18) | [Printer’s wall](cover-18.jpg) | [First](crossing-18.jpg) | [Return](return-18.jpg) | [Wide view](district-ink-junction.jpg) | 0 |
| [Frostwheel](index.html#19) | [Market first aid](cover-19.jpg) | [First](crossing-19.jpg) | [Return](return-19.jpg) | [Wide view](district-frostwheel.jpg) | 0 |
| [Resonance](index.html#20) | [Speaker bank](cover-20.jpg) | [First](crossing-20.jpg) | [Return](return-20.jpg) | [Wide view](district-resonance.jpg) | 0 |
| [Glaze Circuit](index.html#21) | [Kiln vents](cover-21.jpg) | [First](crossing-21.jpg) | [Return](return-21.jpg) | [Wide view](district-glaze-circuit.jpg) | 0 |
| [Rime Ferry](index.html#22) | [Ferry receiver](cover-22.jpg) | [First](crossing-22.jpg) | [Return](return-22.jpg) | [Wide view](district-rime-ferry.jpg) | 0 |
| [Coil Market](index.html#23) | [Courier lockers](cover-23.jpg) | [First](crossing-23.jpg) | [Return](return-23.jpg) | [Wide view](district-coil-market.jpg) | 0 |
| [Rosevault](index.html#24) | [Platform barrier](cover-24.jpg) | [First](crossing-24.jpg) | [Return](return-24.jpg) | [Wide view](district-rosevault.jpg) | 0 |

## Saffron Tideworks replay

[One host and 15 bots](performance.json) shared one recording. Two rounds compared ordinary WebGL and multi-draw in the same build at 800 × 450, using wall time through WebGL completion. Sampled scene pixels, actor IDs and depth masks matched. Timing varies with the machine and its other workloads.

| Detail | Ordinary p50 / p95 (ms) | Multi-draw p50 / p95 (ms) |
|---|---:|---:|
| High | 0.8 / 1.4 | 0.9 / 2.7 |
| Balanced | 1.0 / 1.8 | 1.0 / 2.4 |
| Low | 0.8 / 2.8 | 0.8 / 3.1 |
