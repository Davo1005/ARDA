# Lamplight · Kestrel Cableway

[Open the comparison album](index.html) · [Visit the cableway locally](http://127.0.0.1:5081/?world=kestrel-cableway) · [Repeat the checks](../../../../context/TECHNICAL.md#lamplight-checks)

A passenger holds a lamp beside the boarded window of a stranded gondola. The rescue crew picked up a signal. So did the survey machines. Trace its three amber marks from the car to the two instruments. The long middle stroke sits between two short ones. The marks stay steady throughout the visit.

## See both sides of the car

Choose **Skip → Explore world → Visit front line**. Start each detour at the field radio.

| Route from the radio | At 1× | At 2× | Return |
|---|---|---|---|
| Crew mark → Rescue watch | [Car above the cases](rescue-watch-320-1x.png) | [Glove and lamp](rescue-watch-320-2x.png) | [Rescue gondola](rescue-watch.json) → Back to route |
| Visit crossing → Visit machine → Machine log → Return flash | [Across the snow](return-flash-320-1x.png) | [Signal beside the cross](return-flash-320-2x.png) | [Stalled car](return-flash.json) → Back to route |

The [field radio](webgl-radio-2.jpg) has three tuning knobs. The [powered bay](webgl-cases-1.jpg) carries the signal above its blue strip. The machine keeps a copy on [either side of the lens](webgl-array-2.jpg). At 2× the [rescue view](rescue-watch-1120.jpg) and [reverse view](return-flash-1120.jpg) lift the inspection camera toward the window. Both walks return to ground level. On the narrowest tested screen the lamp is visible at 1×. Use 2× to count the marks.

## Snow and sightlines

[Bookmark](../bookmark/README.md) at `874f81e` is the baseline. Snow covers the existing scree. Two ridges rise beyond the tree line at the [far ramp](webgl-return-1.jpg). The ground, cable, boarding plates and cover keep their original positions.

[56 paired photographs](kestrel.json) cover 14 angles, two zooms and two renderers. All 168 visibility checks passed across three quality levels. Both sides of the radio and case show three marks. Each side of the survey instrument shows two groups of three. The lamp and glove remain visible from both scenic stops. All 108 standing and crouching comparisons preserved the actor masks.

## Movement and contact

- [Four circuits](kestrel-return.json) cover 128 directed walks, 32 crossing trips and 192 additional door round trips across all 16 starting seats and two stances. Bots completed 50 goals without replanning. All 256 directed starting comparisons stayed protected from sight and fire.
- [128 Kestrel races](relay-races.json) retained 56 first entries for cyan and 72 for amber. Median first contact was 2.183 seconds. This measures bot openings. Human team balance remains unmeasured.
- [Kestrel Cableway](sight.json) and [Cinder Library](library-sight.json) each retained 92,160 moving sight samples. The [library doors and crossing](cinder-return.json) were tested again after the paving adjustment.

## Rendering cost

[Twenty matched views](views.json) measure geometry submitted across each map.

| Scene | Vertices before → after | Calls before → after |
|---|---:|---:|
| Kestrel Cableway with multi-draw | 831,618 → 859,986 | 217 → 217 |
| Cinder Library with multi-draw | 1,220,316 → 1,217,610 | 151 → 151 |
| Cinder Library without multi-draw | 1,498,908 → 1,496,586 | 176 → 176 |

The cabin, instruments and ridges add 28,368 submitted vertices and 12 ranges. [Cinder Library](cinder-cost.json) saves work by omitting the underside of an enclosed tray and grouping the paving and index panels. All 56 image pairs, 168 raw frames, 68 depth comparisons, 108 actor trials and the baked shadow matched. Switchyard and Spindle Quay share the cableway module and retain their previous submission totals.

The [16-seat replay](performance.json) compares the two submission paths on Lamplight at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.6 / 2.79 ms on high, 0.6 / 1.4 ms on balanced, 0.7 / 1.8 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

## Across all 24 maps

[Both directions](crossings.json) passed 144 crossing trips. [286 routes](paths.json) retained 196,022 motion frames. [132 cover positions](routes.json) and [11 exposed starting pairs out of 1,536](balance.json) remain unchanged. The [opening suite](races.json) and [relay suite](relay-races.json) each compared 384 races. Gameplay checks covered 2,368 navigation trips and 31 bot rooms.

Both the [320 px](tour-320.json) and [1120 px](tour-1120.json) tours passed 72 stops and 48 cover visits. [Lighting](lighting.json), [static rendering](static.json), [Canvas](fallback.json) and [audio](audio.json) passed. Ambience and local steps start muted. Player preferences persist in that browser.
