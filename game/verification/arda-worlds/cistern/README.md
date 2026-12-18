# Cistern · Dyer’s Cut

[Open the offline album](index.html) · [Visit Dyer’s Cut locally](http://127.0.0.1:5081/?world=marrakesh) · [Repeat the checks](../../../../context/TECHNICAL.md#cistern-checks)

Three drops on the pump match three glazed jars behind the woven screen. From the street you see nine diamonds. From the alley you can see what the machine missed. On the wash line, the survey array and the gate, one amber outline sits beside two filled blue drops.

| From Explore world | At 2× | Return |
|---|---|---|
| Visit front line → Crew mark → Hidden jars | Look for the [painted seals and handles](hidden-jars-320-2x.png) between the tied cloth edges. | Heron seal |
| Visit front line → Visit crossing → Visit outpost → Machine log → Census lens | Look under the [suspended reader](census-lens-320-2x.png). One entry is hollow. | Water census |

[Hidden jars](hidden-jars.json) lowers the viewpoint. [Census lens](census-lens.json) raises it 4.55 m above the same ground position. The original Drying line zoom still looks beneath the cable at the gateway. [Touch](tour-320.json) and [keyboard](tour-1120.json) checks covered all 24 districts in both directions. The [audio test](audio.json) began with ambience and footsteps off and restored the player’s saved settings.

## Walking the alley

The previous study put the camera at (−9, −28). The player’s centre cannot go beyond −27.55 on that side. The new pose (−8.64, −27.54) moves 0.58 m along the sightline. The native walk stopped 11.7 mm inside the boundary, stepped forward about a metre and returned within 2 mm. Preserve that margin when revising the view.

[Vent](dyer-prior.json) and [Cistern](dyer-return.json) produced the same routes, shelter and visibility measurements. Only the publication hash and map revision differed. Both teams tested both stances across 168 directed walks, 40 crossing and stair traversals, 288 door returns and 96 shelter returns. The bots completed 86 legs without replanning. All 256 directed spawn checks remained screened. The [first six seconds](sight.json) matched across 92,160 directional samples.

Across [128 races](canopy-races.json) cyan reached the deck first 63 times and amber 65. The median first contact was 10.5 seconds and the median deck entry 13.367 seconds in both builds. The [24-map comparison](balance.json) retained all 384 starting distances and the same nine open pairs on five other maps. All [144 crossings](crossings.json) and [196,217 movement frames](paths.json) matched.

## When the bots met

The 14-second Gun Game room ended before a shot. We ran two Classic and two Gun Game rooms for 90 seconds each on both builds, with a stationary host and three bots. Every bot fired. The first confirmed opposing bot hit came at 19.571–19.574 seconds on [Vent](dyer-earlier.json) and 19.508–19.510 seconds on [Cistern](dyer-rooms.json). The [separate Classic runs](encounters.json) also recorded hits in Cinder Library and Dyer’s Cut. Timing depends on the local run.

## Rendering and saved houses

The [camera comparison](dyer.json) contains 14 angles at two zooms in WebGL and Canvas. Of 56 pairs, 51 changed. The forward bridge view matched at both zooms on both renderers. Canvas also retained the close street view. The jars stayed hidden from the street. All five mesh bounds held. The 168 feature checks and 108 actor checks passed across three detail levels.

The shared canopy module changes the revision of four maps. Over [20 fixed views](views.json) Dyer’s Cut added 9,342 submitted vertices, rising from 699,750 to 709,092. Draws stayed at 479 and ranges rose from 817 to 818. Kiln Arcade and Rain Gardens retained their original counts. The [Cloudbell stay](cloudbell-cost.json) lost eleven enclosed triangles, saving 99 submitted vertices on each WebGL path. Its images, actors, depths and shadows matched. The [tight fern turn](cloudbell-return.json) still passed in both directions.

The [16-seat replay](performance.json) compares the two submission paths on Cistern at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.8 / 2.0 ms on high, 0.8 / 1.9 ms on balanced, 0.8 / 2.39 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

The fittings attach through the district shared by the game and both archived house scenes. Both draft launches rendered all three jar marks and both faces of the reader. The clean checkout test started from the Git index with a fresh profile and exercised all 34 optional visits.

## Next walk

[Salt Archive](salt-views.jpg) has a four-column case below the damaged receiver. The [chosen angles](salt-zoom.jpg) frame the twelve drawers and the broken dish. The [coordinates](salt-views.json) still need a native travel check before they become visits.
