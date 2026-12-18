# Flask · Tideglass Works

[Open the comparison album](index.html) · [Play locally](http://127.0.0.1:5081/?world=tideglass-works) · [Start on another computer](../../../../context/START-HERE.md) · [Repeat the checks](../../../../context/TECHNICAL.md#flask-checks)

The crew stamps a gold drop on every water flask. Count the three at the pump, then look past the half-raised gate. A fourth flask floats in the ripples beyond the south wall. Compare the two gauges to see where the machine stopped.

Choose **Skip → Explore world → Visit front line**. Each inspection has its own way back.

| From the front line | What to look for | Return |
|---|---|---|
| Crew mark → Sealed flasks → 2× | The view drops to [crouching height beside the pump](sealed-flasks-320-2x.png). See the [touch and keyboard runs](sealed-flasks.json). | Half gate → Back to route |
| Visit crossing → Visit machine → Machine log → Half-raised gate → 2× | The view rises 4.55 m above the normal eye. Both gauges and the orange flag fit on [narrow](half-raised-gate-320-2x.png) and [wide](half-raised-gate-1120-2x.png) screens. [View checks](half-raised-gate.json) | Gate fault → Back to route |

## What changed

Flask compares the 24 worlds against [Trestle](../trestle/README.md) (`976ca76`). Only Tideglass Works and Opal Viaduct changed their map revisions. The walking surfaces, cover, spawn points, combat rules and sound settings are unchanged.

- [Tideglass photographs and visibility](tideglass.json) cover 14 angles at two zoom levels on WebGL and Canvas. Of the 56 pairs, 54 changed. Both renderers retained the previous 2× return view. All 168 feature checks passed.
- Raised caps in the first prototype hid 8 and 14 standing player pixels in two views. The final brass stamps fit the old silhouettes. All 228 and 735 pixels remain visible in those views. All 108 actor comparisons match across three detail settings.
- Raising the gate inspection from 3.3 m to 4.55 m brought the whole flag into view. The water begins outside the playable edge. The raised camera is available only on the tour.

## Movement and sightlines

The [old](tideglass-prior.json) and [new](tideglass-return.json) Tideglass results differ only in server hash and map revision. Both teams tested standing and crouched.

| Check | Result |
|---|---|
| Movement | 88 directed walks, 32 crossing and bypass tests, 96 doorway returns and 96 shelter returns. Both the low timber and the 1.4 m deck remain traversable. |
| Protection | All 256 opening comparisons were screened. The 136 cover and pulse checks and 96 lines to the artwork and water passed. |
| Navigation | 82 bot legs, each with one plan. |
| [First six seconds](sight.json) | Opening sightlines matched across 92,160 samples. |
| [Paired approaches](exposed-approaches-races.json) | Of 128 Tideglass races, cyan reached the deck first 56 times and amber 72. Median first contact stayed at 3.225 s and median first deck entry at 12.6 s. Human win rates remain unmeasured. |

Across the 24 worlds, [286 routes](paths.json) matched over 196,217 movement frames, as did [144 crossing traversals](crossings.json). [All 384 starting positions](balance.json) kept their distances and sightlines. Nine of 1,536 opposing pairs still have immediate sight across five other worlds. Navigation checks covered 2,368 trips in 31 rooms.

The [320 px](tour-320.json) and [1120 px](tour-1120.json) tours each covered 72 stops, 24 crew visits, 24 machine visits and 48 cover visits. All 40 optional detours across 21 worlds passed their return, postcard and exit checks at both widths. [Ambience and footsteps](audio.json) start muted on a fresh profile and respect saved choices.

The [waiting-room repeat](audio.json) used a fresh local account and separate social and ranked files. The first test server had pointed both stores at the same SQLite file. The audio test could pass while the friends panel failed to load. The [check](../../../qa/frontline_audio_check.py) now requires a successful profile response and an empty friends list on the newly registered account. The repeat returned HTTP 200 with no server errors in either browser session.

## Amber seat

In the [first four Trestle rooms](tideglass-earlier.json), all three bots used a device. In [Flask’s initial run](tideglass-rooms.json), first bot hits occurred at 5.545–5.673 s. Both Gun Game rooms recorded all three bots using devices. Each Classic room recorded ten bot hits but only two device users. Amber slot 1 started at (23, 1) and travelled 42.097 m and 48.707 m without a recorded shot.

The [diagnostic](../../../qa/BotNavigationChecks/AmberSeatTrace.cs) follows the actual spawn, chosen opponent, sight, aim, action opportunities and shots. In the [four Trestle repeats](lift-earlier.json) and [four Flask repeats](lift-rooms.json), all three bots used devices. Amber slot 1 first fired at 8.472–8.473 s on Trestle and 8.502–9.527 s on Flask, including 9.437–9.438 s in Flask Classic. The rounds ended about 15–16 s into each 90 s observation. A [Salt Archive control](amber-control.json) tracked its different spawn at (22, 6) in all four rooms. The initial behavior did not recur. Its cause remains open. Only the test harness gained tracing.

## Rendering cost

Across [20 fixed views](views.json), Tideglass rose from 431,988 to 473,964 submitted vertices (+9.72%) and from 266 to 278 ranges. Draws stayed at 175. This increase is the next rendering review. The other 22 unchanged worlds kept their submission counts.

[Opal Viaduct](opal-cost.json) now groups four fixtures spatially and shares circular paint profiles. Submitted vertices fell from 927,600 to 923,376 with multi-draw and from 1,463,472 to 1,461,552 on the single-draw path. No sampled view increased. Draw and range counts held steady. All 56 photo pairs, 168 raw views, 68 depth checks, the baked shadow and 216 actor masks matched. The [walks](opal-return.json) and [opening sightlines](opal-sight.json) also matched.

The [16-seat replay](performance.json) compares the two submission paths on Flask at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.8 / 2.09 ms on high, 0.8 / 1.6 ms on balanced, 0.8 / 1.5 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

[Lighting](lighting.json) · [Static frames](static.json) · [Fallback](fallback.json)

## Next location

For Reedline Conservatory, compare [six early views](reedline-views.jpg) with the [two selected angles](reedline-zoom.jpg). The [camera positions](reedline-views.json) are starting points for checking the nursery bed and its broken power feed. The new scene is still pending.
