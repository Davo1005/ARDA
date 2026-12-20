# Northreed · the return to Cerulean Lift

[Compare the three versions](index.html#motion) · [Inspect both teams](index.html#rise) · [Rosevault corners](glimpse/README.md) · [Run on another computer](../../../../context/START-HERE.md)

Open the local gallery offline. Look at the lower blue enamel strip from the water side of the clinic lamp. In Canvas choose frames 6, 7 and 14 to see why we changed the initial 4 mm design. In the game select Explore world → Light path. The existing sequence is Gold → Three → Moon → Clinic → Stars.

## Why 8 mm

The porters’ lower return mark now echoes the uphill one. It bridges the northern uprights at (6.55, 1.21, −19.89) and adds twelve triangles within the existing 44 cm footprint. Only the fanlight frame changed, from 556 to 568 triangles. The opening, night signal, stairs, delivery, bot routes and room logic are intact.

- [Movement comparison](return/README.md) covers a 61-position approach in WebGL and Canvas. The first release candidate disappeared entirely in three small Canvas frames, a private 6 mm test in one. The 8 mm version remained visible throughout. Five changed pixels in the weakest frame are still easy to miss.
- [Paths and shots](routes/README.md) show 82 newly marked stops across the two assignments. The shaft and frame now explain 1,128 of 2,376 blocked samples. The remaining 1,248 still need visual review. All 94,668 open lines and the earlier eight south contacts survive.
- [Rival silhouettes](lamp/README.md) compare 11,178 masks across the wider scene, 528 focused readings and 1,312 additional crossing views. Of 5,259 previously visible broad samples, 60 cover fewer pixels. None disappears. The thinner pilot reduced 36. Both return directions retain a visible rival.
- [Still views](views/comparison.json) pair 11 cameras at 960 × 540 in both renderers. Five are standing positions. Six use inspection cameras. The fan, crew mark, partial and complete light match pixel for pixel.
- [Game checks](checks/README.md) cover 24 worlds, 22 guided walks, 98 saved states, 2,368 bot visits, 384 pursuits and 3,072 opening races. The default ambience and footsteps remain off. Saved preferences survive. [All 144 atlas images](atlas.json) match Bluewire.

## Performance and handoff

For 360 paired blocks of 800 × 450 WebGL draws, the median finish time went from 15.3 to 15.7 ms and p95 from 32.5 to 34.8 ms. The median paired difference was +0.2 ms overall, +0.2 ms on return and +0.45 ms northbound. The [measurements](timing.json) include both loading orders, both measurement orders, three detail settings and two magnifications. Northbound and return were slower in both orders. Repeat against an identical-build control before attributing the change to the extra faces. These results come from desktop Chrome. Touch was emulated and there was no physical handset test.

[Baseline](../bluewire/README.md) at b7835c1a77d1 · [Release](release.json) with only Cerulean Lift changing to 87f583dd0f2c · [Fresh Git launch](portable.json) · [Touch and keyboard](live.json). The fresh launch used 1,318 Git files and all 1,236 web files. On each player port, 1,144 HTTP assets and all 24 map versions matched. Bakery walk reached Market street, Bread counter and Delivery lane and passed hide, resume, reload and replay.

## Repeat from the repository root

Use Python 3, Playwright, Pillow, Chrome, .NET 10 SDK and Node. Set $old to a running Bluewire origin and $new to Northreed. Use a separate temporary $scratch directory. The gallery check reads the saved files. The other browser commands produce fresh comparisons. For the pilot use a separate copy of Northreed with only the new north bar height changed from .008 to .004 in fanlight.js. See [the motion procedure](return/README.md) for the replay order.

    python -B game/qa/northreed_routes.py verify game/verification/arda-worlds/northreed/routes
    python -B game/qa/northreed_viewer.py --output "$scratch/gallery"
    python -B game/qa/northreed_views.py $old $new "$scratch/views"
    python -B game/qa/northreed_return.py $old $new "$scratch/return"
    python -B game/qa/northreed_cost.py $old $new "$scratch/timing.json"
    python -B game/qa/northreed_glimpse.py $new "$scratch/glimpse"
