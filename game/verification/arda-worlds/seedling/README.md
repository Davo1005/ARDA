# Seedling · Glaze Circuit

19 December 2026 · Compared with [Backbeat](../backbeat/README.md) at `b9bdc6e1`. The only changed map revision is Glaze Circuit (`b02f98e3`).

[Open the comparison album](index.html) locally after cloning, or compare the stills below. To play, follow the [setup guide](../../../../context/START-HERE.md), open [Glaze Circuit](http://127.0.0.1:5081/?world=seoul) and choose **Skip → Explore world → Visit front line → Visit crossing → Cover view → Red jaws**. Use **2×** for the detail view.

| The sorter rejects the bowl | The growers repair it |
| --- | --- |
| ![A crack forks toward the blue diamond on the left](webgl-after-split-2x.png) | ![The same crack filled with gold below five leaves](webgl-after-gold-2x.png) |
| [Original tiles](webgl-before-split-2x.png) · [Touch](visit-split-320.jpg) | [Original tiles](webgl-before-gold-2x.png) · [Desktop](visit-gold-1120.jpg) |

At **Red jaws** find the red X above the bowl. Follow **Split rim → Gold brush → Seed bird → Gold repair** past the two glowing vents. At **First leaves**, the fork in the painted repair matches the one on the original planter. The machine and growing rack bookend the comparison. The new pictures occupy the tile fields between them.

## What changed in play

- [Both approaches](panels.json) offer six optional stops. Reversing the crossing reverses their order. Back to route restores the original view and zoom. The album has ten photo pairs for the story and [both approaches to 24 crossings](crossings.json).
- [Both teams](glaze-return.json) walked the six positions from Kiln vents and back, in both orders, standing and crouched. Each of the 48 forward steps and returns matches its [Backbeat control](glaze-earlier.json). Both crouched test walks still replan once at the older studio jamb. The live steering code is unchanged.
- [The new tile check](tiles.json) keeps the relief inside the existing two solids and away from the central grilles. The dark fork, red X, gold brush, three seeds, gold fork and green leaves register in 96 views across WebGL and Canvas, both faces, two zooms and three detail levels. [The original equipment check](glaze.json) also passed.
- [Sound](audio.json) starts with the background and steps off. The game remembers player choices and silences the mix when muted. The waiting room stayed quiet after Explore closed.

## Cover and bots

[All 3,072 occupied starting views](glaze-depth.json) stayed screened with visible positive controls. [All 960 close views](glaze-local.json) matched around the machine, growers, side vent and both racks. The [mask summary](glaze-sight.json) covers three detail levels at 360 × 204 and 800 × 450. [92,160 moving sight samples](sight.json) produced no new blocked or exposed lines.

[The occupied starting positions](glaze-opening-damage.json) yielded zero hits among 167,424 sampled shots per build. Separate [arm](arm-damage.json) and [west](west-damage.json) checks found no new damaging angle. These stationary samples cover selected aim directions. Players can move into other lines of fire.

[12 paired rooms](glaze-bot-rooms.json) repeated the same bot paths and 167 impacts in Classic and gun-game. All 36 bots moved and 24 fired. The stationary host took 56 impacts and bots took 111. See also the [four independent encounters](encounters.json), 3,456 opening races across [ten suites](races.json) and [286 directed walks](paths.json) with 196,788 matching frames.

## Rendering and scope

[Five fixed views](views.json) kept 533 draws in total. Submitted ranges increased from 968 to 987 and submitted vertices from 1,026,429 to 1,039,029. The [empty tour](tour-times.json) used 288 timed draws per build per tier. Both builds measured 0.2 ms median at High and Balanced, and 0.1 ms at Low. The timings describe this desktop session only.

[The 120-frame replay](performance.json) compares two draw paths on Seedling with one host and 15 bots. High detail with multi-draw measured 2.16 and 2.23 ms at the 95th percentile. [Static rendering](static.json), [lighting](lighting.json), [Canvas](fallback.json), [desktop](tour-1120.json) and [emulated touch](tour-320.json) covered all 24 maps. No physical phone or live multiplayer latency test was performed.

A fresh checkout of the launch files passed 43 draft file checks and served the same 24 map revisions. See [reproduction commands](../../../../context/TECHNICAL.md#seedling-checks) and [the next assignment](../../../../tasks/engineering/city-exploration.md#next-in-line).
