# Frost · Coalclay

[Open the offline album](index.html) in a local checkout. Compare [Chime](../chime/README.md) at `6b9c27e` against Frost at 14 locations, two magnifications and two rendering paths. Use the slider to reveal the earlier street.

## Follow the repaired jars

Open [Coalclay](http://127.0.0.1:5081/?world=gyumri), skip the film, choose **Explore world → Visit front line** and start at the van.

| Walk | What to find |
|---|---|
| Crew mark → Drying yard → 2× | Look beyond the snowy rail for [eight pots with gold seams](webgl-yard-2.jpg). Two straw pads are empty. Choose **Mended jar** to see the cream and green pair in the van. |
| Visit crossing → Visit machine → Machine log → Cold kilns | [Three doors](webgl-kilns-1.jpg) sit under the severed wires. Choose **Power diversion** to compare them with the five live cells. |

[Drying yard](drying-yard.json) and [Cold kilns](cold-kilns.json) passed touch and keyboard checks. The crew visit lowers the camera when magnified. The 320 px and 1120 px tests include photos, a one-metre step, restoration of the saved camera and zoom, and direct return. The full set now has 47 optional visits across 24 worlds.

The west and north turns previously showed [only the painted distance](../chime/coalclay-edge.jpg). The [shelf](canvas-west-2.jpg) and [power feeder](canvas-north-2.jpg) sit beyond the playable boundary. The rail stays continuous. One post moved 65 cm along it to clear the lower shelf. The wider street continues to a row of stone houses. No new door leads out of the map.

## Visibility

[The yard comparison](coalclay.json) checks the position of every new face. Each must lie wholly beyond one boundary plane, with the paving allowed to meet the edge. Projected windows count pixels for each repair, pad, live line and broken lead separately. This keeps snow crossing one wire from counting as an extra wire. The suite captured 56 photo pairs, 168 feature views and 72 actor masks. All masks matched.

The [original van and kilns](kiln-visibility.json) passed another 96 feature checks and 72 actor masks. The [station](station-visibility.json) passed 168 feature checks and 108 masks. Use the [reproduction commands](../../../../context/TECHNICAL.md#frost-checks) to regenerate the separate photo sets for these two checks.

## Both teams

The [earlier](coalclay-prior.json) and [current](coalclay-return.json) Coalclay walks differ only in revision and server digest. The old camera stopped 0.552 m short of the forward step. Moving the stop back along its sightline let both teams complete the step standing and crouched. Every return came within 2 mm of Mended jar. Forty server rays reached the eight pots and two pads.

- All 16 starts stayed protected. The station tests in [Rosevault](rosevault-return.json) reproduced their earlier results.
- Coalclay passed 224 doorway returns, 60 house frontage visits, 24 directed workshop walks, 16 ground bypasses, 12 kiln shutter checks and 60 bot legs. The [corner regression](coalclay-turn.json) reproduced the archived stall. All 12 production trials passed.
- [Coalclay](sight.json) and [Rosevault](rosevault-sight.json) each matched 92,160 moving samples without a position or visibility change.
- [All maps](routes.json) kept 132 covers and both ramps. [286 paths](paths.json) matched over 196,217 frames. The [opening check](balance.json) retained the nine existing exposed pairs in five other worlds. The [district](dispatch.json), [garden](access.json) and [workshop](pier.json) circuits passed 96, 128 and 176 return trips plus 34 rail checks.
- [Phone](tour-320.json) and [desktop](tour-1120.json) each passed 72 stops, 72 returns and 48 cover visits. [Audio](audio.json) starts with ambience and steps disabled and respects saved choices. The sign-in, waiting room, mute, indoor transition and hidden-tab checks passed.

### First arrival by seat

The [Coalclay race](coalclay-races.json) and the [three-world suite](races.json) preserved all 512 first-arrival and contact comparisons. [The seat breakdown](seat-arrivals.json) compares each start against eight opponents on each of two deck marks. All 16 seat traces match the baseline. A win here means reaching the deck first.

| Seat | Cyan first of 16 | Amber first of 16 |
|---|---:|---:|
| 1 | 6 | 13 |
| 2 | 4 | 12 |
| 3 | 16 | 13 |
| 4 | 2 | 11 |
| 5 | 14 | 11 |
| 6 | 1 | 4 |
| 7 | 2 | 3 |
| 8 | 4 | 11 |
| Total | 49 | 78 |

Cyan 1 and amber 8 tied once. Amber’s median route measured 46.438 m and 12.742 s, compared with 49.501 m and 13.442 s for cyan. With cyan assigned mark A, amber arrived first 44 times. With cyan assigned B, amber arrived first 34 times. Distance alone cannot explain each result. Cyan 3 travelled about a metre farther than cyan 1 and arrived 138 ticks sooner. Compare their turn speeds and blocked steps before considering any change to starts or steering.

The [earlier](coalclay-earlier.json) and [current](coalclay-rooms.json) Coalclay rooms and the [earlier](rosevault-earlier.json) and [current](rosevault-rooms.json) station rooms sampled two games per mode, classic and gun-game. One stationary host and three bots took part in each 90-second observation. All 16 games finished and all three bots used a device in each. Bot-to-bot impacts ranged from 8 to 13 in the new Coalclay rooms.

## Rendering

The [Canvas edge test](coalclay-edge.json) counted depth pixels at 640 × 360 in four alternating pairs. All three crouched 2× frames previously had zero geometry pixels. The west turn now fills 230,400 pixels, the north turn 223,726 and the new visit 229,798. The [two-server turn test](coalclay-repeat.json) records drawing and synchronous readback independently.

| Median in Chrome on this computer | Chime | Frost |
|---|---:|---:|
| Scene preparation with image decode in a fresh context | 304.95 ms | 330.25 ms |
| First render including software geometry preparation | 502.15 ms | 525.55 ms |
| Subsequent decoded render at the van | 21.3 ms | 25.4 ms |
| Additional one-pixel readback on the decoded turn | 4.05 ms | 3.75 ms |

The scenery adds work. Browser and server caches can be warm and concurrent tests can affect wall time. In [20 fixed views](views.json) the yard added 224,706 submitted vertices, 94 ranges and seven calls. The next cost check should start with concealed wood faces, the vessel rings and house grouping. [Rosevault](rosevault-cost.json) saved 18,048 vertices and ten ranges by separating the dial bezels. The single-draw path saved 26,880 vertices and four calls. Its 244 polygons, 168 raw close views, 56 JPEG pairs, 68 depth comparisons and 216 actor masks matched.

[The local replay](performance.json) uses one host and 15 bots on a 37 m Coalclay route, 143 frames over 12.61 seconds. This compares multi-draw off and on in Frost. Both modes matched colour, actor identities and masks across three detail levels. High median frame time was 0.7 ms off and 0.8 ms on. The 95th percentiles were 1.6 and 1.89 ms. [Static](static.json), [lighting](lighting.json) and [software rendering](fallback.json) checks passed across the 24 maps. These times are specific to this run.

## Next field check

[Six views of Rime Ferry](ferry-views.jpg) show the sluice control from both banks. Camera 3 faces the entire diagram. Camera 2 failed the preliminary clearance test. Check the [survey coordinates](ferry-views.json) on the server before adopting a stop.

[Continuation guide](../../../../context/START-HERE.md) · [Next assignments](../../../../tasks/engineering/city-exploration.md#next-in-line)
