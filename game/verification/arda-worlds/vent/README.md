# Vent · Cloudbell Conservatory

[Compare Rill and Vent offline](index.html) · [Open the conservatory locally](http://127.0.0.1:5081/?world=cloudbell-conservatory) · [Repeat the checks](../../../../context/TECHNICAL.md#vent-checks)

The irrigation system checks the pumps twice. Each time, pressure surges past the gold line. The growers have locked one roof panel open. Look for the same gold on the three tanks, the gauge faces and the wheel beside the fan.

| From Explore world | What to look for at 2× | Return |
|---|---|---|
| Visit front line → Machine log → Roof vent | Follow the two blue checks and red peaks up to the [stay beneath the glass](roof-vent-320-2x.png). | Pressure spike |
| Visit front line → Visit crossing → Visit outpost → Crew mark → Twin gauges | Compare the [blue and red needles](twin-gauges-320-2x.png) with the water levels. | Glass dome |

The [roof inspection](roof-vent.json) lifts the camera 9.8 m directly above (33, 32). The [gauge view](twin-gauges.json) moves back 0.55 m from the preview and turns slightly to clear the full-screen control. The player’s feet stay on the ground. [Touch](tour-320.json) and [keyboard](tour-1120.json) visits restore the route and zoom. The [audio check](audio.json) starts with ambience and footsteps off and checks that saved choices survive a reload.

## The turn by the ferns

The [Rill walk](cloudbell-prior.json) and the [Vent walk](cloudbell-return.json) differ only in the server hash and map revision. Both teams returned standing and crouched. The checks cover 128 route walks, 24 ramp and bypass runs, 128 door returns, 96 shelter returns and 82 bot legs without replanning.

The old guide point (12.08, 27.12) falls 7 cm inside the clearance required around the propagation bench. Walkers turn when they come within 55 cm of the point. The tightest actual passes left 3.03 cm standing and 13.16 cm crouched. Keep testing both directions. The bench, guide and collision shapes remain in place.

All 16 starts screened the opposing team in both stances. The [moving sight check](sight.json) matched across 92,160 samples. In [128 paired races](canopy-races.json) cyan reached the deck first 63 times and amber 65. The median first contact was 6.975 seconds. Median first entry was 16.733 seconds. Both results matched Rill.

## When the bots first fired

The 14-second Gun Game sample ended without a shot on both builds. We ran two 90-second rooms per mode with three bots and a stationary host. The [four Rill rooms](glass-prior.json) recorded the first opposing bot hit at 15.439 seconds. The [four Vent rooms](glass-rooms.json) recorded it between 14.978 and 15.430 seconds. All three bots fired in each room. The first clear line between torsos measures neither aim nor firing range.

Across all 24 maps the [144 crossing runs](crossings.json) and [196,217 movement frames](paths.json) matched. The [start check](balance.json) kept all 384 distances and the same nine open pairs on five other maps. Only Cloudbell Conservatory and Rain Gardens changed revisions.

## Rendering

[Fourteen cameras](cloudbell.json) at two zooms in WebGL and Canvas produced 56 comparisons. Fifty changed. The approach at both zooms and the return at 2× stayed identical in each renderer. All four model bounds held and 108 actor checks matched across three detail levels.

The [20 fixed views](views.json) in Cloudbell submitted 944,187 vertices, up 3,735 from 940,452. Draw calls rose from 341 to 342 and ranges from 675 to 677. In [Rain Gardens](rain-cost.json) the basin shares positions and the two enclosed brace caps are gone. Over 20 views the multi-draw path dropped from 572,862 to 572,790 vertices and single draws from 745,854 to 745,782. The 56 photos, 168 raw frames, 108 actor tests, depth checks and baked shadows matched.

The [16-seat replay](performance.json) compares the two submission paths on Vent at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.8 / 1.61 ms on high, 0.8 / 1.5 ms on balanced, 0.9 / 1.8 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

## Next walk

[Dyer’s Cut](dyer-views.jpg) has patterned screens beneath a suspended scanner. The [chosen views](dyer-zoom.jpg) keep the lens in frame at both zooms. The [coordinates](dyer-views.json) are for the next art and travel pass.
