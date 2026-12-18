# Reed · Reedline Conservatory

[See the before and after views](index.html) · [Open the game locally](http://127.0.0.1:5081/?world=reedline-conservatory) · [Start on another computer](../../../../context/START-HERE.md) · [Repeat the checks](../../../../context/TECHNICAL.md#reed-checks)

During the blackout the crew carried three cuttings out of the glasshouse. A hand crank powers one lamp. The machine still detects a single amber signal. Start with **Skip → Explore world → Visit front line**.

| Where to go | What to look for | Return |
|---|---|---|
| Machine log → Broken feed → 2× | Follow the copper line to the [two disconnected terminals](broken-feed-320-2x.png). The beacon beneath the middle fan matches the peak on the five-cell bank. [Visit results](broken-feed.json) | Nursery feed → Back to route |
| Visit crossing → Visit outpost → Crew mark → Nursery lamp → 2× | Trace the lead from the crank to the [middle lamp](nursery-lamp-320-2x.png). Compare the three shoots with the three seed heads on the original plate. [Visit results](nursery-lamp.json) | Reed cuttings → Back to route |

The first cable ends touched the fan ring on the narrow screen. The raised pair sits on a dark plate above it. Compare the [ground approach](broken-feed-320-1x.png) with the [raised lens](broken-feed-1120-2x.png). Only inspection at 2× raises the camera, by 2.98 m. The player stays beside the crossing.

## What changed

Reed updates two worlds relative to [Flask](../flask/README.md) (`ebbe4f5`). Reedline gains the nursery and glasshouse details and a pair of straps around the freight crate’s white sprout. Tideglass draws existing geometry in a different order. The other 22 map revisions, all starts, cover, walk surfaces and combat settings stay as before.

[Fourteen viewpoints](reedline.json) at both zoom levels on WebGL and Canvas produced 56 changed photo pairs. All 168 feature views passed, including the two cable runs at the shed and the three plants with one lit hood. All five cells are visible from the original machine stop. At 2× the close reverse view against the wall frames the three central cells. The four original models kept their bounds. All 108 player silhouette comparisons matched.

## Movement and cover

The [Flask](reedline-prior.json) and [Reed](reedline-return.json) walks differ only in revision and server hash. Both teams tested standing and crouched.

| Check | Result |
|---|---|
| Both inspections | Eight one-metre walks and returns within 2 mm. All 80 lines to the fixtures cleared the playable geometry, including the 16 checks to the lifted terminals. |
| Movement | 168 directed walks, 24 crossing and bypass trips, 288 door returns, 96 shelter returns. |
| Protection | 256 opening checks screened. 144 directional cover and pulse checks passed. [First-six-second visibility](sight.json) matched across 92,160 samples. |
| Bot navigation | 106 legs, each with one plan. On the two relay lanes, first mutual hits and first sight coincided at ticks 269 and 104 standing, 518 and 199 crouched. |
| [Paired approaches](exposed-approaches-races.json) | Cyan arrived first 62 times and amber 66 times in 128 races, matching Flask. Median first contact was 3.092 s and median first deck entry 11.4 s. Human win rates remain unmeasured. |

Across the 24 worlds, [286 routes](paths.json) matched for 196,217 movement frames. [144 crossings](crossings.json) and all [384 starting positions](balance.json) retained their paths or sightlines. Nine of the 1,536 opposing pairs in five other worlds have initial sight. Navigation covered 2,368 bot trips in 31 rooms.

The [320 px touch](tour-320.json) and [1120 px keyboard](tour-1120.json) runs each covered 72 tour stops, 24 crew marks, 24 machine logs and 48 cover visits. All 42 optional visits across 22 worlds passed the zoom, postcard and return checks at both widths. The crew, machine and cover JSON files are the unchanged Flask reference positions. [Audio](audio.json) starts with ambience and footsteps off, honours saved choices and goes silent after leaving inspection. The new waiting-room account loaded its profile with HTTP 200.

## Amber seat

Each edition ran two Classic rooms and two Gun Game rooms for 90 seconds each. Rounds ended inside that window. All rooms recorded bot impacts. Three of four rooms in each edition recorded all three bots firing. In the other room, the amber bot starting at (5, 24) moved without a recorded shot.

| Room | Distance sampled | Scheduled actions while tracking an opponent |
|---|---|---|
| [Flask, Classic 2](reedline-earlier.json) | 96.566 m | 9.820 s |
| [Reed, Gun Game 1](reedline-rooms.json) | 117.564 m | 22.179 s and 22.926 s |

At those three sampled actions the opponent was visible but aim was off and the pulse path was not clear. Other ticks did show clear aim. The [observer](../../../qa/BotNavigationChecks/AmberSeatTrace.cs) reads state after each simulation step, which limits causal conclusions. Combat rules were left unchanged. All three bots used devices in every Tideglass room on [Flask](tideglass-earlier.json) and [Reed](tideglass-rooms.json).

## Rendering cost

In [20 fixed views](views.json), Reedline rose from 776,571 to 816,423 submitted vertices (+5.13%) and from 353 to 373 ranges. Draws stayed at 175. Review the feed, fan ribs and repeated bed faces next.

[Tideglass Works](tideglass-cost.json) now batches the five fittings beside the waterfront and groups the reflections from west to east. Multi-draw fell from 473,964 to 460,140 vertices and from 278 to 277 ranges at 175 draws. Individual submissions fell from 618,732 to 591,276 vertices and from 215 to 214 calls. No measured view increased. The 56 photo pairs, 168 raw frames, 68 depth comparisons, baked shadow and 216 actor masks matched. So did 24 additional staff views at the 60 cm and 110 cm stops. Both standing witnesses retained 228 and 735 pixels. [Movement](tideglass-return.json) and [opening visibility](tideglass-sight.json) matched.

The [16-seat replay](performance.json) compares the two submission paths on Reed at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.5 / 1.1 ms on high, 0.5 / 1.89 ms on balanced, 0.45 / 0.9 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

[Lighting](lighting.json) · [Static views](static.json) · [Fallback](fallback.json)

## Next location

[Saffron Tideworks](saffron-views.jpg) has a marked clinic case and a distant scoop wheel. The [second survey](saffron-zoom.jpg) places the wheel’s whole upper rim in frame at 2×. The [two positions](saffron-views.json) passed client clearance checks. Native movement and new artwork are pending.
