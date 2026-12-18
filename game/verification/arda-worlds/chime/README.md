# Chime · Rosevault at four

[Open the comparison album](index.html) in a local checkout or [start the game](../../../../context/START-HERE.md). The baseline for these pictures is [Vane](../vane/README.md) at `b9625f0`. The album has 14 positions at two zoom levels in WebGL and Canvas. Drag the divider or use the arrow keys to compare.

## The porters’ signal

[Explore Rosevault](http://127.0.0.1:5081/?world=yerevan) and choose **Visit front line**. The station staff can send their call when the machine signal skips a beat.

| From the first stop | What to look for | Return |
|---|---|---|
| Machine log → Sorter pause → 2× | A [clock caught between the jaws](webgl-sorter-2.jpg) and a short amber break in the six cyan ticks. Look below the arm for the earlier circuit trace. | Clock echo → Back to route |
| Visit crossing → Visit outpost → Crew mark → Radio link → 2× | The [matching clock](webgl-radio-2.jpg) hangs between the straps. Follow the white repair to the two outer terminals. | Station clock → Back to route |
| Visit crossing → Cover view | The [platform relay](webgl-relay-1.jpg) still has its original copper bridge. | Back to route |

[Radio link](radio-link.json) and [Sorter pause](sorter-pause.json) passed touch and keyboard checks at 320 and 1120 pixels. Their 2× views lower the eye to crouching height. The original [Station clock close-up](webgl-crew-2.jpg) centres on the terminals and crops out the new token. Use Radio link to see both together. [All 46 extra visits](../../../qa/ferry_banks_check.py) across 24 worlds saved a postcard, restored the camera and accepted direct exit. A clean export launched with an isolated profile and completed the 46 returns and offline album at both widths.

The [fixture check](rosevault.json) compares 56 photo pairs and 168 visibility samples, with 20 changed images per renderer. The new radio and sorter parts fit inside their respective housings. All 108 player masks matched at three detail settings. The [approach](crossing-24.jpg) and [return](return-24.jpg) keep the deck in view.

## Routes and live rooms

The [prior](rosevault-prior.json) and [current](rosevault-return.json) station circuits differ only in map revision and server hash. Both teams walked upright and crouched. The runs cover 192 directed walks, 40 crossing trials, 416 returns through 13 open doors, 96 shelter returns, 152 checks of the equipment sightlines and 264 cover and lane sightlines. Both bots completed their 53 legs. The flat bypasses stayed at ground level. The eight steps from the two new viewpoints returned within 2 mm.

| Evidence | Result |
|---|---|
| [Station openings](races.json) | Cyan and amber each reached the deck first 64 times. No opposing start was exposed. Median first moving contact was 1.85 s. |
| [Saffron openings](saffron-races.json) | The split stayed 60 to 68. Across both suites, all 512 races retained their original timings. The [winch](saffron-return.json) still protects the same starts. |
| [Station motion](sight.json) and [wheel motion](saffron-sight.json) | 92,160 samples per map. No player position or sightline changed. |
| [All maps](routes.json) and [paths](paths.json) | 132 covers, both ramps and ground bypasses. 286 directed paths matched over 196,217 frames. The bot run covered 2,368 trips in 31 rooms. |
| [Opening sightlines](balance.json) | Nine of 1,536 pairs have a direct line across five maps, unchanged. Switchyard has four, Coil Market has two, Breakwater, Opal Viaduct and Resonance have one each. |
| [District access](dispatch.json), [gardens](access.json) and [workshops](pier.json) | 96, 128 and 176 return trips respectively, plus 34 rail trips. |
| [Phone](tour-320.json) and [desktop](tour-1120.json) | 72 stops and returns, 48 cover visits and both [crossing directions](crossings.json) on each world. |
| [Audio](audio.json) | Ambience and own footsteps start off. Saved settings, steps alone, stereo, indoor return, hidden tabs, mute and the signed-in profile passed. |

Each [earlier station](rosevault-earlier.json), [current station](rosevault-rooms.json), [earlier wheel](saffron-earlier.json) and [current wheel](saffron-rooms.json) run used four 90-second observations with one stationary host and three bots. Both modes were sampled twice. All three bots used a device in each observation. The first Chime station gun-game was still active at the cutoff, with a recorded shot at 89.547 s and 15 bot-to-bot impacts. In a [repeat of all four station observations](rosevault-followup.json) all four games finished within 57.01 s and all three bots used a device in each run. Live room timing varies with scheduling.

## Canvas

[Same-art comparison](raster.json) uses the candidate scene and sends identical camera and effect data to each implementation of SoftwareWorld. The new renderer rejects triangles wholly outside a shared frustum plane and bypasses texture and lighting work on fully occluded spans. Every colour and depth bit matched across 266 pairs at 640 × 360 before compositing. During the four 18-step station turns the median software draw dropped from 53.90 to 40.85 ms, about 24% on this machine. That timing excludes the final display and pixel readback.

[Two-server test](rosevault-repeat.json) alternates the order in four pairs. Each page also tests an image-decoded view at 800 × 450. The median decoded render, including software drawing, changed from 47.65 to 37.60 ms. The median additional one-pixel readback took 4.30 and 4.45 ms respectively. Browser caches may be warm. The [full map sweep](fallback.json) still recorded 12 initial timed samples over 100 ms, including a 534.4 ms sample in Resonance. The second timed samples were all at or below 52.6 ms. These measurements include scheduling and synchronous readback. They cannot isolate the cause of each long frame.

## WebGL

[The fixed views](views.json) added 40,260 submitted vertices and five ranges in Rosevault at 641 calls across 20 poses. [Saffron](saffron-cost.json) saved 7,488 submitted vertices and 16 ranges at 341 calls by grouping fixtures in a different order. The single-draw path saved 16,704 vertices and eight calls. Its 19 scoops, 468 polygons and four partial player silhouettes stayed intact. The Saffron comparison isolates ordering with the previous renderer. The full candidate also passed the same 56 photo comparisons and 108 player masks.

[The 16-seat replay](performance.json) compares multi-draw off and on in Chime. The recording covers 143 states, 59.2 metres and 12.59 seconds. The two modes matched static colour, full scene pixels, actor identities and masks at all three detail settings. High median and 95th percentile were 2.3 and 3.2 ms with multi-draw off, 2.3 and 3.6 ms with it on. These local timings do not predict frame rates on another computer. [Lighting](lighting.json) and [static camera comparisons](static.json) passed on all maps.

## Next field check

In Coalclay, [two crouched turns beyond the van](coalclay-edge.jpg) show only the skyline and ground gradient in both renderers. Those two views also returned empty depth buffers with both versions of SoftwareWorld. Reuse the [camera positions](coalclay-edge.json) to check a future extension of the street beyond the playable boundary.

[Reproduction commands](../../../../context/TECHNICAL.md#chime-checks) · [Next work](../../../../tasks/engineering/city-exploration.md#next-in-line)
