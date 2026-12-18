# Foundry · Kiln Arcade

[Open the comparison album](index.html) · [Visit the foundry locally](http://127.0.0.1:5081/?world=kiln-arcade) · [Repeat the checks](../../../../context/TECHNICAL.md#foundry-checks)

The firing crew used a medical brace to interrupt the assembly line. Look for the two gold ties on the middle roll of dressings, in the last die beside three cast hands and above the trolley bumper. The old shift signal hangs between the two stacks.

| From Explore world | Detail | Return |
|---|---|---|
| Visit front line → Machine log → Trolley splint | [Stand back](trolley-splint-320-1x.png) or [crouch at 2×](trolley-splint-320-2x.png) to see the straps below the axle. | Casting queue |
| Visit front line → Visit crossing → Visit outpost → Crew mark → Shift signal | [Look up at the spark](shift-signal-320-2x.png) and compare it with the [aid station emblem](webgl-crew-1.jpg). | Night furnaces |

The [trolley](trolley-splint.json) and [signal](shift-signal.json) visits preserve the saved zoom. All 28 optional walks passed on touch and keyboard. The album works offline with 14 camera positions, two zoom levels and WebGL and Canvas comparisons against Aperture (`5f850d6`). The approach looking toward the brick tower matches at both zooms on both renderers. The other 52 frame pairs changed.

## Why move the first seat?

The original centreline allowed a shot at two opponents before anyone moved. A trial screen stopped the shots and also stopped the main walk. We dropped the screen, kept all seven walking points on x = 0 and moved the first cyan spawn east along the existing wall. All other starts, cover, doors and ramps retain their positions.

| Check | [Aperture](kiln-prior.json) | [Foundry](kiln-return.json) |
|---|---:|---:|
| First cyan position (x, z) | 0, −16 | 2.25, −16 |
| Initial pairs with mutual sight and hits, standing | 2 / 64 | 0 / 64 |
| Initial pairs with mutual sight and hits, crouching | 2 / 64 | 0 / 64 |
| First cyan seat’s grid route to deck centre | 32 m | 30.25 m |
| Cyan / amber first deck entries over 128 races | 65 / 63 | 62 / 66 |
| Median first contact | 6.100 s | 6.425 s |
| Median first deck entry | 10.583 s | 10.700 s |

[Seven offsets](kiln-offsets.json) removed the initial contacts. The two westward positions produced only 60 or 61 cyan arrivals. The chosen position leaves more of the player behind the wall than the smaller eastward shifts and has the same 62–66 split as the 2.5 m move. The grid distance and the timing of an actual bot using a selected deck mark measure different things. In the [paired races](canopy-races.json) the first contact moved later 15 times and stayed unchanged 113 times. These are scripted arrivals. Human match results remain unmeasured.

The [first six seconds](sight.json) cover 92,160 directional observations. Only the relocated runner changed track, over 720 samples. The wall screened 992 previously visible samples and exposed zero new ones. The [balance check](balance.json) compares both actual maps and rejects any other layout difference. Nine initial pairs across five other maps remain, down from eleven across six.

## Movement and visibility

- Both teams completed the [standing and crouched circuits](kiln-return.json), including 136 directed walks, 24 ramp traversals, 160 spawn and doorway round trips, and eight straight runs through the seven original points. Both bot circuits used one plan per leg across all 82 legs. The elevated spark is scenery. The wall still stops the ordinary ground-level shot.
- [Equipment checks](kiln.json) separate the three joints at both zooms and all three detail tiers. All 108 actor comparisons matched in front of cover, behind it and at the edge. The first prototype hid the narrow openings between rolls. The final version attaches each plate to one roll.
- [Crossings](crossings.json) cover both directions in all 24 worlds and three movement modes. [Recorded walks](paths.json) match for 196,022 frames over 286 routes. [All starts](routes.json) retain access to the deck and ground bypass. [Bot checks](canopy-races.json) covered 2,368 navigation trips and 31 rooms. Separate [live encounters](encounters.json) sampled Cinder Library and Dyer’s Cut.
- [Phone](tour-320.json) and [desktop](tour-1120.json) runs checked all 72 front-line stops, crew, machine and cover returns. [Sound checks](audio.json) verify silent defaults and persistence of the player’s choice.

## Rendering

Across [20 matched views per map](views.json), Kiln Arcade rose from 661,398 to 667,620 submitted vertices (+0.94%). Draws held at 177 and ranges fell from 333 to 332. The shared workshop module also revised the asset identifiers of Rain Gardens, Cloudbell Conservatory and Dyer’s Cut. Their fixed-view submission counts matched.

[Parallax](parallax-cost.json) shares the endpoints of five brass scales and draws the seven lane markers in reverse construction order. The 20 views saved 768 multi-draw vertices and 576 fallback vertices. All 168 raw views, the shadow, depth and actor masks matched. [Exposure I and II](plates.json), [bot turns](parallax-return.json) and [movement](peak-sight.json) passed again.

The [16-seat replay](performance.json) compares the two submission paths on Foundry at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.7 / 1.6 ms on high, 0.7 / 1.7 ms on balanced, 0.7 / 1.5 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

[Lighting](lighting.json) · [Static frames](static.json) · [Fallback](fallback.json) · [Previous album](../aperture/index.html)
