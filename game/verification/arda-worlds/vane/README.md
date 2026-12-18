# Vane · Saffron Tideworks

[Open the comparison album](index.html) · [Play locally](http://127.0.0.1:5081/?world=saffron-tideworks) · [Start on a second computer](../../../../context/START-HERE.md) · [Repeat the tests](../../../../context/TECHNICAL.md#vane-checks)

The sorting machine has stopped with the clinic’s supplies still on the line. The medics have made a hand lift out of a scoop from the brine wheel. A pair of ivory stripes ties the loose scoop to the empty mount.

Choose **Skip → Explore world → Visit front line**. Look for the original clinic crosses on the first stop.

| Route | What to inspect | Return |
|---|---|---|
| Crew mark → Open latch → 2× | The [crouched view](open-latch-320-2x.png) shows a red catch swung away from the keeper and a second strap holding fast. [Touch and keyboard](open-latch.json) | Clinic case → Back to route |
| Visit crossing → Cover view | Find the [vent marked with two bars](webgl-cover-2.jpg) beneath the manual winch. The discharge cable still hangs across the front. | Back to route |
| Visit crossing → Visit machine → Machine log → Missing vane → 2× | Trace the [stripes on the tackle](webgl-machine-2.jpg) to the [bare mount at twelve o’clock](missing-vane-320-2x.png). Compare the [wide view](missing-vane-1120-2x.png) with the ground approach. [Visit results](missing-vane.json) | Hoist hold → Back to route |

The upper rim previously looked complete despite the missing-vane clue. Nineteen folded scoops now sit around the original drive ring. The slot at the top retains two red tabs. The brine channel and paddles stay beyond the north wall. Magnifying the wheel raises only the inspection view by 8.58 m.

## Artwork and visibility

The [14 viewpoints](saffron.json) compare Vane with [Reed](../reed/README.md) (`c0dd448`). WebGL and Canvas at two magnifications produced 56 pairs. Of these, 55 show changed pixels. Only [the magnified Canvas approach](canvas-approach-2.jpg) matches the previous picture exactly. All 168 feature views passed at three detail settings.

The first lift plate covered narrow gaps between the parcels. From the two test directions it hid 32 and 23 standing player pixels and 9 and 8 crouched pixels. The final fittings sit on each parcel separately. Standing witnesses retain all 143 and 226 pixels and crouched witnesses all 47 and 88 pixels. The 108 actor comparisons match at the case, machine and clinic winch.

## Routes and protection

The [earlier](saffron-prior.json) and [current](saffron-return.json) Saffron runs differ only in server hash and map revision. Both teams tested standing and crouched.

| Test | Result |
|---|---|
| Both inspections | Eight one-metre walks and returns within 2 mm. All 88 lines to the hardware passed. |
| Movement | 88 directed routes, 32 deck and bypass trips, 128 door returns and 96 shelter returns. The gauge hall, tidal apron, salt pan footbridge and grading shed remain accessible. |
| Cover | 176 directional sight and pulse checks. All 256 directed opening tests were screened. The winch covers cyan 7 against amber 3 and 5. From crouching amber 5 the ramp intercepts the ray first. |
| Bot turns | 82 legs, each planned once. First sight and the two mutual hits coincide on both approaches at tick 23 standing and tick 36 crouched. |
| [Moving sightlines](sight.json) | All 92,160 samples matched over the first six seconds. |
| [Paired approaches](saffron-races.json) | Of 128 races, cyan reached the deck first 60 times and amber 68, matching Reed. Median contact stayed at 2.142 s and median deck entry at 8.05 s. Human win rates remain unmeasured. |

Across the 24 worlds, [286 walks](paths.json) matched for 196,217 movement frames. [144 crossing traversals](crossings.json) and all [384 starts](balance.json) kept their routes and starting sightlines. Nine of 1,536 opposing pairs on five other maps still have initial sight. Bot navigation covered 2,368 trips in 31 rooms.

[Touch at 320 px](tour-320.json) and [keyboard at 1120 px](tour-1120.json) each covered 72 tour stops, 24 crew marks, 24 machine logs and 48 cover visits. The crew, machine and cover files are the unchanged reference positions. All 44 optional visits in 23 worlds passed inspection, postcard, exit and return checks. [Audio](audio.json) starts with ambience and footsteps muted, remembers the player’s choices and stops after closing inspection. The waiting-room profile returned HTTP 200.

## Live rooms

Each edition ran two Classic and two Gun Game rooms for 90 seconds each. In all eight Saffron runs, three bots used devices. The second amber bot started at (25, 1). First bot impacts were observed at 4.381 s on [Reed](saffron-earlier.json) and 4.407 s on [Vane](saffron-rooms.json). Every room recorded 10–18 bot impacts. These are separate live observations.

Reedline still has intermittent rounds in which the amber bot at (5, 24) moves without firing. This occurred in [four of four earlier rooms](reedline-earlier.json) and [one of four current rooms](reedline-rooms.json). On the scheduled actions with a target in those runs the observed aim was off and the pulse path was blocked. The observer samples state after each step, so the counts alone cannot establish a change in behavior. No combat rules changed.

## Rendering cost

Across [20 fixed views](views.json), Saffron grew from 598,968 to 632,736 submitted vertices (+5.64%) and from 595 to 617 ranges. Draw calls stayed at 341. The new scoops and the foam below them are the next rendering review. The remaining 22 unaffected worlds retained their revisions and submission counts.

[Reedline Conservatory](reedline-cost.json) kept all 402 authored polygons. Multi-draw submissions fell from 816,423 to 803,367 vertices and from 373 to 360 ranges at 175 draws. Individual submissions fell from 1,129,767 to 1,095,975 vertices and from 232 to 231 calls. No sampled view increased. All 56 photo pairs, 168 raw frames, 68 depth checks, the baked shadow and 216 actor masks matched. [Walks](reedline-return.json) and [opening sightlines](reedline-sight.json) also matched.

The [16-seat replay](performance.json) compares the two submission paths on Vane at 800 × 450. Local median / 95th percentile frame times with multi-draw were 1.0 / 1.79 ms on high, 0.9 / 1.9 ms on balanced, 1.0 / 1.8 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

[Lighting](lighting.json) · [Static frames](static.json) · [Fallback](fallback.json)

## Next location

[Rosevault’s six trial views](rosevault-views.jpg) include a dark alcove in the upper right. Avoid that angle. [Two alternative positions](rosevault-zoom.jpg) frame the porters’ radio beneath the arches and the foundry arm beside the square. The [camera file](rosevault-views.json) records both magnifications. Native movement and artwork remain pending.

### Canvas follow-up

Rosevault has the same map revision in both builds. The [24-world Canvas run](fallback.json) recorded 309.8 and 52.3 ms on two different headings there. [Four additional pairs](rosevault-fallback.json) showed long frames in both builds. Before explicitly waiting for image decoding, three of eight views returned 1,796 sampled colours and the others 1,866. After waiting, all eight returned 1,866. One decoded frame still took 654.8 ms. A matching colour count does not establish identical pixels. The measurements include scheduling, and the second view may benefit from warm resources.

The [repeatable check](../../../qa/rosevault_fallback_check.py) records both timings, the scene revision and colour counts for each new page. See the [second run](rosevault-repeat.json) and [test steps](../../../../context/TECHNICAL.md#rosevault-canvas-follow-up). Investigate the long frames before adding detail to the station.
