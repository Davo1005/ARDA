# Boom · Rime Ferry

[Open the comparison album](index.html) or compare the [crew sail](webgl-sail-1.jpg) with the [machine shutters](webgl-signal-1.jpg). Each pair shows Winch on the left and Boom on the right. The album has 28 positions and zooms, with a WebGL and a Canvas pair for each. It also runs offline.

From **Explore world → Visit front line** use **Crew mark → Both banks → 2× → Winter ferry** to look across the water. For the other side, use **Visit crossing → Visit machine → Machine log → Hand release → Sluice lock**. The [crew](both-banks-320.jpg) and [machine](hand-release-320.jpg) controls were exercised at 320 and 1120 px.

## What the player can see

The canal already stopped shots. Its new pontoon gives that barrier a visible location. A rope holds the stitched sail on the west face. Moving the life ring towards the ramp keeps it clear of the tide gauge. On the east face three luminous bars echo the lock signal above a lowered arm. The [model](boom.json) stays in the water footprint. The [original lock views](lock-visibility.json), ramps and [both banks’ return routes](rime-return.json) passed.

We compared the [same opening pairs](boom-edges.json) in both directions with both stances. Each edition used 512 accepted shots and three detail levels per pose.

| Edition | Fully hidden views out of 1,536 | Canal contacts | Quay contacts | Players hit |
|---|---:|---:|---:|---:|
| [Winch](before.jpg) | 216 | 480 | 32 | 0 |
| [Two new starts alone](pilot.jpg) | 180 | 476 | 36 | 0 |
| [Boom](after.jpg) | 1,536 | 476 | 36 | 0 |

The second and third rows isolate the effect of the sail and shutters. In [768 views at first contact and 96 later views](moving.json), every clear target stayed visible with the same pixel mask. [Crossing photographs](crossing.jpg) show the approach. In [128 standing races](panel-rays.json), all 44,064 sampled torso lines through the central plane of the panel below 2.20 m were already blocked by the server. These samples cover the tested walks.

## Who gets to the bridge first

Only two starts moved. The other 14 kept their original coordinates and headings. In [128 races](races.json) with the deck marks exchanged, cyan and amber went from 48–80 to 64–64 first entries. Median contact stayed at 3.4 seconds.

| Start | Old (x, z) | New (x, z) | Deck arrival at 60 Hz |
|---|---|---|---|
| Cyan 7 | (−12, −19) | (−12, −19.5) | 257 → 187 ticks |
| Amber 5 | (10, −14) | (10.5, −13) | 301 → 388 ticks |

[Timing by opponent](boom-timing.json) shows 102 unchanged first contacts, 16 later and 10 earlier. The earlier contacts all involve cyan 7 and move by at most seven ticks. [Moving sight](sight.json) stayed closed in the opening second. Across the full 92,160 directional samples, 1,816 became screened and 52 became exposed.

**Retreat needs a separate check.** With amber 5 held fixed at their first standing contact, cyan 7 breaks sight in 10 or 11 ticks instead of 16. There is no screened cover goal within the bot’s 6 m search at that point. The shortest [measured walks to grid cover](panel-rays.json) increased from 4.90 m to 9.54 and 10.74 m. This test steers the defender to the destination. The bot’s own decision still needs verification. In four 90-second rooms per release, the first bot impact moved from [6.127–6.572 s](rime-earlier.json) to [5.577–5.622 s](rime-rooms.json). Equal deck entries alone do not establish match balance.

## Rendering cost and other maps

- In [20 fixed views](views.json), Rime Ferry went from 1,224,579 to 1,250,343 submitted vertices, with 13 more ranges and four more draws. The first [Canvas visit](fallback.json) took 244.2 ms. Eight [repeat draws with decoded assets](boom-repeat.json) took 36.4–57.1 ms on this machine.
- The [143-frame recording](stockholm.json.gz) contains one test host and 15 bots. None of the 12 regular frame samples caught an exposed actor. Adding frames 93, 96 and 99 to those samples caught 35, 15,197 and 8,728 visible actor pixels. The [replay](performance.json) compares multi-draw off and on within Boom. Colour, depth masks and visible actor IDs matched on all three settings. Timings are local measurements.
- On Opal Viaduct, [grouping the scanner and optics](winch-cost.json) saves eight ranges and 5,376 submitted vertices across the same 20 views. Single-draw submission saves 27,648 vertices. The two photo suites, actor masks, shadows and depth agree. The [18 controlled host comparisons](winch-hosts.json) cover Tuner and Winch. The six cyan host runs kept their first bot impact times. For the twelve standing or crouching amber host runs, bot-on-bot impacts went from zero to one or two.
- Across [24 maps](balance.json), no standing pair had an immediate aimed shot. [144 crossing trips](crossings.json), [286 route comparisons](paths.json), [2,368 bot trips and 31 rooms](dispatch-races.json), [phone](tour-320.json) and [desktop](tour-1120.json) tours passed. [Audio](audio.json) starts with ambience and steps off and remembers the player’s choice.

## Next inspection

The [standing survey](survey.json) and [annotated overview](overview.png) flag Parallax. The [closer stance test](optics.jpg) uses a different raster. Of [613 visible pixel centres](optics-edges.json) in views with a torso shot blocked by the receiver, 433 clear its top and 180 intersect its 1.30 m box. Preserve the former when fitting the casing. Kestrel has three open horizontal offsets to verify independently.

[Reproduce the checks](../../../../context/TECHNICAL.md#boom-checks) · [Previous release](../winch/README.md)
