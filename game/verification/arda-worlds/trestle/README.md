# Trestle · Opal Viaduct

A stranded car sits behind a steel lattice. The cyan forecast on the station chart runs across a break in the track. The surveyors marked their own route in red below the arches. Find the same marks on the van and the footbridge beneath the car.

[Compare Ledger and Trestle](index.html) from a local checkout. [Launch ARDA](../../../../context/START-HERE.md), then [open Opal Viaduct](http://127.0.0.1:5081/?world=opal-viaduct) and choose **Skip → Explore world → Visit front line**.

| From the survey van | What to find at 2× | Back |
|---|---|---|
| Crew mark → Footpath chart | [Three pins](footpath-chart-320-2x.png) mark the red line under three arches. Follow the train’s forecast to the red cross. | Broken span → Back to route |
| Visit crossing → Visit machine → Machine log → Stranded car | [Five windows and a cable loop](stranded-car-320-2x.png) above the lower footpath. Look for the striped nose through the steelwork. | Span survey → Back to route |

The [first position](../ledger/opal-zoom.jpg) put the last windows behind the phone’s fullscreen button. Turning at the same point lost the cable loop at 800 × 450. Moving to (14.45, 22), turning to π + 0.095 and lifting only the 2× camera by 11.5 m preserved both. [Phone](stranded-car-320-1x.png) and [desktop](stranded-car-1120-2x.png) tests include the visible game controls.

## What changed and what stayed fixed

- [56 pairs](opal.json) cover 14 cameras at both zooms in WebGL and Canvas. Fifty changed. Both return views stayed identical on each renderer, as did the two Canvas views from inside the station. All 168 feature checks and 108 actor comparisons passed, including the van, scanner and original wall carrying the chart.
- [Footpath chart](footpath-chart.json) and [Stranded car](stranded-car.json) passed at 320 px by touch and 1120 px by keyboard with muted audio, exported postcards and return to moved or magnified views. [Audio](audio.json) starts with ambience and footsteps off and restores the player’s preferences.
- [Original](opal-prior.json) and [current](opal-return.json) native results match except for revision and server hash. Both teams, standing and crouched, returned within 2 mm at both cameras. All 48 camera rays were clear. Eight gameplay pulses toward the high carriage still met the pavilion footprint. The other 40 were clear.
- The same checks covered 112 directed walks, 24 ramp and bypass trips, 192 door and 96 shelter returns, 232 sight and impact probes, 40 zone samples and 90 bot legs. The eight existing lane returns and 16 cabinet legs kept their timings.
- The first cyan and amber positions still see each other. The other 63 pairs are protected. [Moving sight](sight.json) matched on 92,160 directional samples. [128 races](dispatch-races.json) split 64 to 64. Median contact remained 4.567 seconds and deck entry 13.783 seconds.
- All three bots used a device in every 90-second observation on [Ledger](opal-earlier.json) and [Trestle](opal-rooms.json). First hits between bots came at 13.75–13.96 seconds, close to the short room cutoff. The navigation suite covered 2,368 trips and 31 rooms.
- Across all 24 maps, [286 paths](paths.json) matched on 196,217 frames and [144 crossing trips](crossings.json) stayed intact. Nine of [1,536 spawn pairs](balance.json) have a direct line of sight. The [phone](tour-320.json) and [desktop](tour-1120.json) tours restored the camera and zoom.

## Salt Archive investigation

The [new observer](../../../qa/BotNavigationChecks/AmberSeatTrace.cs) follows amber slot 1 at (22, 6). It records changes in the chosen opponent, health, spawn, torso sight and aim after simulation ticks. A 90-second observation can include a finished round. A post-tick line of sight can change after a hit or respawn.

On [Ledger](salt-earlier.json), both Classic rounds ended within 13 seconds. The amber bot had an opponent at two scheduled action times, around 3.26 and 6.15 seconds. Both times the path was blocked. In the longer Gun Game rounds the same seat first fired around 14.71 seconds. In all four [Trestle rooms](salt-rooms.json) it fired around 2.85 seconds. These samples explain how a moving bot can finish without firing. They do not establish what happened in the earlier uninstrumented rounds. No gameplay rules changed.

## Rendering

[Twenty views](views.json) of Opal Viaduct rose from 898,698 to 927,600 submitted vertices and from 373 to 374 ranges with 136 draws. [Salt Archive](salt-cost.json) grouped the four register fixtures and removed two enclosed copper faces. Submitted vertices fell by 3,984 with multi-draw and 3,216 on the single-draw path. All 56 pairs, 168 raw frames, 68 depth checks and 216 actor masks matched. The crouching silhouette retained 104 pixels on all three tiers. Counts held on the other 22 maps.

The [16-seat replay](performance.json) compares the two submission paths on Trestle at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.7 / 1.39 ms on high, 0.7 / 1.6 ms on balanced, 0.7 / 1.5 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

See [static cameras](static.json), [lighting](lighting.json), [fallback](fallback.json) and [reproduction commands](../../../../context/TECHNICAL.md#trestle-checks).

## Next · Tideglass Works

[Six trials](tideglass-views.jpg) revealed a wall directly behind the water point. [The selected angles](tideglass-zoom.jpg) face the three flasks and the gap below the raised gate. Verify [both positions](tideglass-views.json) in the native server before adding visits.
