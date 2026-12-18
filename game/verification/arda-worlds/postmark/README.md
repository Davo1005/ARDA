# Postmark · Coil Market

[Before and after](index.html) · [Play locally](http://127.0.0.1:5081/?world=tokyo) · [Repeat the checks](../../../../context/TECHNICAL.md#postmark-checks)

The sorter has stopped a paper letter between two cyan signals. The couriers deliver it by hand. Follow the split chevron in the gold seal from the truck’s door to the wallet on its shutter, then find the matching seal on one of two closed drawers. The other envelope still carries a blue routing label.

## Follow the post

Choose **Skip → Explore world → Visit front line**. Both detours are optional. Start at the courier truck for each one.

| Detour | Phone at 1× | Phone at 2× | Return |
|---|---|---|---|
| Crew mark → Locker row | [Van and gate](locker-row-320-1x.png) | [Two envelopes](locker-row-320-2x.png) | [Sealed letter](locker-row.json) → Back to route |
| Visit crossing → Visit machine → Machine log → Sorting tray | [Survey lens](sorting-tray-320-1x.png) | [Paper in the clamp](sorting-tray-320-2x.png) | [Parcel hold](sorting-tray.json) → Back to route |

[Touch](tour-320.json) and [keyboard](tour-1120.json) runs cover both directions on all 24 maps. The fourteen optional detours across the game also returned to their saved views after zooming, moving and saving postcards.

## What to look for

- The number on the gantry used to read backwards on the return approach. Check the [approach](index.html#9) and [return](index.html#11) in both renderers. The zero is to the left of the seven on both faces. The chain rollers support a strapped case beside each sign. The case hangs above the street.
- [Camera checks](coil.json) cover 14 views at two zooms and three detail levels in WebGL and Canvas. Both directions show the two envelopes, the raised mail carrier and the seal. The 56 comparisons use fixed poses. The approach is offset from the single locker that obstructs the centre of the street.
- All 108 WebGL actor masks match Sprout across the truck, sorter and lockers. The mounts stay within the previous equipment bounds. [Moving sight](sight.json) matched in 92,160 samples and [Glaze Circuit](seed-sight.json) matched in a separate 92,160.
- [Both teams](coil-return.json) walked the 51.28 m route from Parcel hold to the sealed letter through gate 07 and the lockers. Each of four circuits covered 60 directed walks, 13 doors, eight rooms, both slopes of the 1.1 m deck and the flat bypass. The clear sight line under the railway measures 25 m. The deck screens a crouched torso. The lockers and sorter block torso sight in both stances. The two production bots completed all 26 legs on their first plans.
- Coil Market, Opal Viaduct and Saffron Tideworks share the dispatch module. Glaze Circuit has a local change. The other 20 maps kept their revisions and crossing images. [All 144 traversals](crossings.json), [384 starts and 132 cover pieces](routes.json), [286 recorded walks](paths.json) and [2,368 bot trips](races.json) passed. The [audio check](audio.json) confirms silent background and footsteps on a new profile and saved settings on return. Human balance remains unmeasured.

## The studio turn

[Glaze Circuit’s north doorway](glaze-return.json) separates a scripted walk from live navigation. The crouched script targets a tangent. It stops 0.37 micrometres inside the expanded wall boundary at the corner, then follows the next navigation row, 40 cm farther north. A separate test split the turn and cleared the jamb by 5.99 mm. Both production bots cleared it by 23.98 mm on tick 40 without contact or replanning. Live steering and historic paths are unchanged.

## Rendering cost

Across [20 fixed views](views.json), Coil Market stayed at 779 draw calls. The new hardware raised the submitted vertex count from 2,149,161 to 2,182,305. Review the back faces of the new clamps and carriers before adding more detail.

[Glaze Circuit](glaze-cost.json) went from 551 to 533 calls and saved 6,684 submitted vertices on both paths. Three buried faces and 128 duplicate source positions were removed. The 52 comparison images, 156 raw frames, 66 depth comparisons, baked shadow and 72 actor trials matched Sprout.

The [16-seat replay](performance.json) compares the two submission paths on Postmark at 800 × 450. Local median / 95th percentile frame times with multi-draw were 1.4 / 5.6 ms on high, 1.0 / 4.07 ms on balanced, 1.0 / 5.0 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.
