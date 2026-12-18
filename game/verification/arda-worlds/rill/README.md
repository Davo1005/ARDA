# Rill · Rain Gardens

[Open the offline comparison](index.html) · [Enter Rain Gardens locally](http://127.0.0.1:5081/?world=rain-gardens) · [Run the checks](../../../../context/TECHNICAL.md#rill-checks)

The growers have nine seed trays. The survey head can only see eight. Follow the blue drops from the nursery chest to the waterproof cover and compare its position with the gap on the scanner.

| From Explore world | Look for | Return |
|---|---|---|
| Visit front line → Crew mark → Hidden tray | Find the [lower middle tray](hidden-tray-320-1x.png) in the passage behind the rack. Use [2×](hidden-tray-320-2x.png) to see the stitched seam and copper eyelets. | Rain leaf |
| Visit front line → Visit crossing → Visit machine → Machine log → Rain gauge | Look beside the [seven-leaf sensor](rain-gauge-320-1x.png). The [copper bowl](rain-gauge-320-2x.png) feeds the blue column above the collection rail. | Missing tray |

Compare the [nursery](webgl-cover-2.jpg) with the [scanner](webgl-machine-2.jpg). The top rows each hold three green marks. In the bottom row, two marks flank one amber outline. The two sides of the survey head agree even though the grid changes sides beside the lens.

## What changed

Rill compares the 24 published worlds against Foundry (`23c891a`). Two have artwork or rendering changes. Cloudbell Conservatory and Dyer’s Cut also received new asset revisions because they load the shared workshop module. Their submissions at the fixed cameras match. No level layout, spawn, ramp, collision shape, weapon or sound setting changed.

- The [album](index.html) contains 14 views at two zoom levels on WebGL and Canvas. Of 56 comparisons, 52 show changed pixels. The four views facing the willows across the return ramp match exactly.
- [Visibility checks](rain.json) count the three rows separately in all three detail settings on both renderers. The three cover models retain their original bounds. The collector extends the roof model by 0.9765 m toward the interior above the greenhouse. The roof height stays the same. Across the 108 actor comparisons, no player pixels were gained or lost. [Hidden tray](hidden-tray.json) uses the crouched eye at 2×. [Rain gauge](rain-gauge.json) raises the inspection view by 5.85 m without changing the walking position.
- [Kiln Arcade](kiln-cost.json) drops two brace caps enclosed in the steel rail. The casting panels now group related faces. Across 20 views, multi-draw submissions fell from 667,620 to 665,664 vertices and from 332 to 331 ranges. Fallback submissions fell from 943,140 to 943,104 vertices. All 56 photo pairs, 168 raw views and 108 actor trials matched, including both ties and three separate joints. [Kiln routes](kiln-return.json) and [opening sightlines](kiln-sight.json) also matched.

## Routes and opening balance

The [Foundry](rain-prior.json) and [Rill](rain-return.json) runs differ only in the server hash and map revision. Both teams followed the same routes while standing and crouching.

| Test | Result |
|---|---|
| Original and current Seed Exchange walks | Both the archived 36.10 m turn and the released 36.65 m turn passed. The three flower exhibits remain accessible. |
| Movement | 112 directed routes, 24 crossings and ground bypasses, 160 doorway and gate returns, 96 shelter returns. Maximum spawn return error was 2 mm. |
| Bot turns | 78 legs, one plan per leg. |
| Opening protection | Every opposing pair was screened in both stances. [Six-second motion](sight.json) matched in all 92,160 directional observations. |
| [Paired races](canopy-races.json) | First deck entries stayed at 64 per team. Median first contact was 3.567 s and first entry was 12.067 s. Human match outcomes remain unmeasured. |

Across all worlds, [286 routes](paths.json) matched over 196,217 movement frames. This comparison starts at the actual Foundry spawns, including the moved Kiln Arcade seat. [144 crossing traversals](crossings.json) matched in both directions. [All 384 seats](balance.json) kept their opening sightlines and deck distances. Nine opposing pairs in five other worlds still have initial sight. Bot checks covered 2,368 navigation trips in 31 rooms. Separate [live encounters](encounters.json) sampled Cinder Library and Dyer’s Cut.

The [320 px](tour-320.json) and [1120 px](tour-1120.json) tours covered the existing 72 stops and all 48 cover visits on each layout. The 30 optional detours preserve route exits, zoom and postcard capture. [Audio](audio.json) starts with ambience and footsteps muted and retains the player’s choices.

## Rendering cost

In [20 fixed views](views.json), Rain Gardens rose from 551,661 to 572,862 submitted vertices (+3.84%). The combined draw count rose from 185 to 186. The next rendering review will examine the collector, scanner and repeated drops.

The [16-seat replay](performance.json) compares the two submission paths on Rill at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.6 / 1.39 ms on high, 0.7 / 1.79 ms on balanced, 0.6 / 1.29 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

[Lighting](lighting.json) · [Static frames](static.json) · [Fallback](fallback.json) · [Previous album](../foundry/index.html)
