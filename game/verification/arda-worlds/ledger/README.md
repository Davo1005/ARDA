# Ledger · Salt Archive

The crew left a red register between two salt peaks on their radio patch. Find the folded paper under a drawer pull. On the roof and the charge bank, the machine has read eleven of twelve slots. The third slot in the middle row is dark in the cabinet and outlined in amber on both displays.

[Open the comparison gallery](index.html) from a local checkout, or [start the game](../../../../context/START-HERE.md) and [visit Salt Archive](http://127.0.0.1:5081/?world=salt-archive). Select **Skip → Explore world** to look around without a player account.

| Start at Visit front line | Look for | Return |
|---|---|---|
| Machine log → Dish reader → 2× | [The missing return](dish-reader-320-2x.png) in the broken dish. All three missing mirror petals remain visible. | Missing record → Back to route |
| Visit crossing → Visit outpost → Crew mark → Paper drawer → 2× | [The corner of the paper](paper-drawer-320-2x.png) under the handle. The crew used the same red binding on the radio patch. | Salt peaks → Back to route |

## Visibility and controls

At 2×, Paper drawer crouches and Dish reader lifts the inspection camera 7.19 m above its ground position at (35.5, 12.5). The [drawer](paper-drawer.json) and [dish](dish-reader.json) checks cover travel, both zoom levels, postcards and all exits with touch at 320 px and keyboard at 1120 px. The tests also covered all 34 previous side trips. [Fresh sessions](audio.json) start with ambience and footsteps off. Saved choices survive a reload.

The first battery display spanned the gaps between stacks. It left just 42 of 104 player pixels visible from one crouching angle. Four separate strips preserved all 104. The [final comparison](salt.json) against Cistern found no lost or gained silhouette pixels in 108 actor trials at three quality settings. The four updated models retained their original bounds.

WebGL and Canvas each supplied 14 angles at two zooms. Of [56 photograph pairs](index.html), 50 changed. The original approach at 2× and both return views matched on both renderers. The 168 feature checks include a crop of the central 320 pixels of the dish view to exclude the distant charge bank on the right. Both grids read `xxxx / xxox / xxxx`.

## Movement, cover and combat

[Before](salt-prior.json) and [after](salt-return.json) differ only in revision and server hash. Cyan and amber, standing and crouched, completed 104 directed walks, 24 crossing and bypass trips, 160 door returns, 96 shelter returns and 208 sight and impact probes. Bots used one plan on each of 98 legs. All 16 starts remained screened. The elevated photo can see the roof reader while the original wall still stops gameplay pulses.

[Moving sight](sight.json) matched on 92,160 samples during the first six seconds. [128 paired starts](sightlines-races.json) gave cyan 59 first entries, amber 68 and one tie. Median first contact stayed at 2.242 seconds and median first deck entry at 6.867 seconds. The wider navigation suite reported 2,368 legs and 31 rooms.

**One bot needs follow-up.** All four [Ledger rooms](salt-rooms.json) and all four [Cistern rooms](salt-earlier.json) recorded bot hits within 3.2 seconds. All three bots used a device in each Classic room. In Gun Game the amber bot from (22, 6) moved 43.882 m without a recorded use in Ledger sample 2. It also moved without a recorded use in both Cistern samples. Track its target and life state before changing behaviour. The release keeps the existing bot logic.

Across the 24 maps, [286 paths](paths.json) matched for 196,217 frames, [144 crossing trips](crossings.json) matched and all 384 [start distances](balance.json) stayed fixed. Nine of 1,536 opposing pairs can see each other at spawn across five other maps. [Phone](tour-320.json) and [desktop](tour-1120.json) tours returned to the original camera and zoom.

## Rendering

[Twenty views](views.json) of Salt Archive rose from 367,881 to 383,358 submitted vertices and from 260 to 276 ranges. [Dyer’s Cut](dyer-cost.json) dropped three buried shelf faces and two enclosed brace ends. Shared jug profiles reduced trigonometric pairs from 1,068 to 22. Submitted vertices fell by 432 on each path, to 708,660 with multi-draw and 911,028 without it. All 56 photo pairs, 168 feature rows, 108 actor trials, 68 depth comparisons and the baked shadow matched. The other 22 maps kept their counts.

The [16-seat replay](performance.json) compares the two submission paths on Ledger at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.7 / 1.4 ms on high, 0.7 / 1.3 ms on balanced, 0.7 / 1.39 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

[Static cameras](static.json), [lighting](lighting.json), [fallback rendering](fallback.json) and [reproduction commands](../../../../context/TECHNICAL.md#ledger-checks) are available for review.

## Next inspection · Opal Viaduct

[Six trials](opal-views.jpg) narrowed the choice to [the survey chart and the broken rail](opal-zoom.jpg). The second ground angle keeps the cable clear of the pavilion. Check [both proposed positions](opal-views.json) on the server before adding visits. The pictures show the current map.
