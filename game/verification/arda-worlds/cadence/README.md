# Cadence · Resonance

[View the offline comparisons](index.html) · [Explore Resonance](http://127.0.0.1:5081/?world=rio-de-janeiro) · [Repeat the checks](../../../../context/TECHNICAL.md#cadence-checks) · [Previous release](../spindle/README.md)

The musicians send five beats before speaking. The field radio, horn tower and offshore trawler repeat the same sequence of short and long amber marks. The AI answers with four identical cyan pulses. Only the middle strip in the bank of three speakers still works. You can follow the exchange with the volume off.

## Where to look

Choose **Explore world → Visit front line**. Both branches remember the camera position and zoom.

| From the first stop | What to look for | Return |
|---|---|---|
| Machine log → [Centre strip](centre-strip-1120.jpg) | The four lights in the centre and blanking plates on both sides | Carrier loop |
| Visit crossing → Visit outpost → Crew mark → [Radio lane](radio-lane-1120.jpg) | The mast above the five keys and the microphone grille | Five beats |

On a 320 × 568 phone with the clue open, [Radio lane at 1×](radio-lane-320-1x.png) shows the radio and tower together. [At 2×](radio-lane-320-2x.png) the keys fill more of the frame and the horns sit above the crop. The [speaker view](centre-strip-320-1x.png) keeps all three cabinets visible. [At 2×](centre-strip-320-2x.png) the lights remain in frame while the base is cropped. The [radio](radio-lane.json) and [speaker](centre-strip.json) checks include a one-metre step, two return paths and postcard saves.

Walk to the seawall and look out over the water for the [trawler](webgl-broadside-1.jpg). Its aerial and pennants also appear above the [AI receiver](webgl-relay-1.jpg). The vessel is scenery outside the arena.

## Two teams and both stances

- The [route check](resonance-return.json) exercises the 21.81 m walk from the field set to the relay in both directions. It includes four doors, five rooms, the original district walks, the ground bypass and the raised crossing. At the two waterfront viewpoints, eight one-second pushes stopped at x = 9.6 without penetrating the seawall. Both standing bots completed 22 legs in total without replanning.
- The 1.1 m deck screens a crouched player’s torso and leaves a standing torso visible across its width. The speaker bank blocks both stances from either side. The adjacent 8.5 m lane stays open. All [92,160 directional samples](sight.json) matched Spindle.
- The [image check](resonance.json) compares 12 cameras at two zoom settings in WebGL and Canvas across three detail settings. All 144 feature views passed and all 108 actor depth masks matched. The geometry check separately requires four lights on each face of the centre cabinet. A six-pixel edge fragment in one 2× diagnostic initially registered as a fifth light. Excluding narrow fragments below 1% of matching pixels fixed the count. Both comparisons produced identical images and actor masks.

## Cost and wider controls

Over [20 fixed views](views.json) Resonance submitted 1,878 fewer vertices with 480 draw calls in both builds. [Frostwheel](snow-cost.json) saved 360 vertices with multi-draw and 168 without, retaining all 144 native views, 40 fixed images, 144 actor masks and the baked shadow. Removing all 24 hidden faces raised the submission counts. The released change removes four. [Frostwheel movement](frostwheel-return.json) · [Frostwheel sight](snow-sight.json)

The [16-seat replay](performance.json) compares two rendering paths on this build at 800 × 450. With multi-draw, local 95th percentile frame times were 4.20 ms on High, 3.70 ms on Balanced and 3.55 ms on Low. These are local measurements. [Static rendering](static.json) · [Lighting](lighting.json) · [Fallback](fallback.json)

Across 24 maps, [routes](routes.json) covered 384 spawns and 132 cover entries. [Crossings](crossings.json) included 144 traversals and [286 recorded walks](paths.json) kept all 196,022 movement frames. The [phone](tour-320.json) and [desktop](tour-1120.json) tours each visited 48 cover approaches. [Audio](audio.json) kept background and footsteps silent by default and restored the saved mix.

[Bot navigation](races.json) covered 2,368 trips and 31 rooms. Both opening suites, including [the dispatch routes](truck-races.json), matched Spindle. At Dyer’s Cut, all three bots advanced in every room. Two used a device in each of the [first two samples](encounters.json). All three did in the [repeat](encounters-repeat.json) and the [Spindle control](encounters-spindle.json). These rooms do not isolate the cause of that variation. The next check will track first contact per bot. Human match balance remains unmeasured.
