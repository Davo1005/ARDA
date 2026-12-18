# Aperture · Parallax

[Open the comparison album](index.html) · [Visit the summit locally](http://127.0.0.1:5081/?world=observatory) · [Repeat the checks](../../../../context/TECHNICAL.md#aperture-checks)

The hill crew can fit one message between sweeps of the optical array. A brass ring on their field radio has a gap at one o’clock. Find that same gap around the machine lens and on the old star chart. The three instruments hold the pattern steady so it can be read at any time with the sound off.

## Read the instruments

Choose **Skip → Explore world → Visit front line**. Start each route at the survey array.

| Route from the array | At 1× | At 2× | Return |
|---|---|---|---|
| Machine log → Star dial | [Chart and field radio](star-dial-320-1x.png) | [Gap above the hand](star-dial-320-2x.png) | [Blind interval](star-dial.json) → Back to route |
| Visit crossing → Visit outpost → Crew mark → Mirror lane | [Mirrors and dome](mirror-lane-320-1x.png) | [Three marked frames](mirror-lane-320-2x.png) | [Listening dish](mirror-lane.json) → Back to route |

Compare the [radio needle](webgl-crew-2.jpg), [survey lens](webgl-machine-2.jpg) and [chart](webgl-chart-1.jpg). The chart keeps its original stars and red arm. The [three sets of mirror scratches](webgl-cover-2.jpg) sit below gold tabs. Arrow markers in the ploughed lane point to the chart beside the dome. The enlarged inspection lens rises 56 cm to keep the rim in frame. Foot positions stay on the snow.

## Check the photographic plates

From **Explore world**, select **Visit Photographic Plate Cabinet**. Press **Exposure I** and watch a single star move down and to the right. Press **Exposure II** to return. The [switch test](plates.json) compares bright clusters in both directions so individual snowflakes do not count as stars. It checks the original exposure returns at the same zoom using touch and keyboard.

| Width | 1× | 2× |
|---|---|---|
| 320 px | [Plate pair](plates-320-1x.png) | [Detail](plates-320-2x.png) |
| 1120 px | [Plate pair](plates-1120-1x.png) | [Detail](plates-1120-2x.png) |

## Travel and visibility

[Selvedge](../selvedge/README.md) at `a58e220` is the baseline. [56 paired photographs](parallax.json) cover 14 angles at two zooms with WebGL and Canvas. In each renderer the two ramp views at both zooms and the magnified optical array remain unchanged. All 168 feature checks and 108 actor comparisons passed. The radio, machine, mirror crates and optical array retain their bounds.

- [Four circuits](parallax-return.json) cover both teams and stances, 48 directed walks, 24 crossings and 128 additional returns from all 16 starting seats. These include two approaches to the solid dome doors and both open approaches to the photographic cabinet. The doors are painted landmarks. Both bots completed 62 legs without replanning. All 256 opposing seat checks remained protected.
- [128 Parallax races](dispatch-races.json) retained 63 first entries for cyan and 65 for amber, with median first contact at 4.867 seconds. These are bot results. Human matches remain unmeasured.
- [Parallax](sight.json) and [Spindle Quay](quay-sight.json) each retained all 92,160 moving sight samples. The [35 original views of the dome doors](dispatch.json) remain clear. The [harbour retest](spindle-return.json) covers the workshop, cutter and timber ramp.

## Rendering cost

[Twenty matched views](views.json) measure submitted geometry across each map.

| Scene | Vertices before → after | Calls before → after |
|---|---:|---:|
| Parallax with multi-draw | 625,500 → 632,844 | 136 → 133 |
| Spindle Quay with multi-draw | 1,182,837 → 1,181,061 | 491 → 491 |
| Spindle Quay without multi-draw | 1,408,437 → 1,407,237 | 857 → 856 |

Parallax added 7,344 vertices and six ranges. [Removing six enclosed faces inside the dock gantry](spindle-cost.json) saved 1,776 submitted vertices with multi-draw and 1,200 without. All 56 photographs, 168 raw frames, 68 depth comparisons, 108 actor trials and the baked shadow matched Spindle Quay’s previous build.

The [16-seat replay](performance.json) compares the two submission paths on Aperture at 800 × 450. Local median / 95th percentile frame times with multi-draw were 1.2 / 1.99 ms on high, 1.1 / 1.9 ms on balanced, 1.1 / 1.9 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

## Across all 24 maps

[Both directions](crossings.json) passed 144 crossing trips. [286 routes](paths.json) preserved 196,022 motion frames. [132 cover positions](routes.json) and the [11 exposed spawn pairs out of 1,536](balance.json) stayed unchanged. The [opening suite](races.json) and [dispatch suite](dispatch-races.json) each compared 384 races. Gameplay checks covered 2,368 navigation trips and 31 bot rooms.

The [320 px](tour-320.json) and [1120 px](tour-1120.json) tours each cover 72 stops and 48 cover visits. [Lighting](lighting.json), [static rendering](static.json), [Canvas](fallback.json) and [audio](audio.json) passed. Ambience and local steps start muted. The browser remembers the player’s choices.
