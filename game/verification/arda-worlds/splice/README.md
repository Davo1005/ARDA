# Splice · Opal Viaduct

[Compare the van, panels and scanner](index.html) or [step through the opening](step.html#sight) from a local checkout. The pages work offline. The album also covers the return approach and first contact grid for [all 24 maps](first-arrivals.json). Both pages were exercised at 320 and 1120 CSS pixels in Chrome. Phone results use emulation.

## A crossing the machine invented

The inspectors painted a broken rail plate on their van. Four bolt holes cut through the plate, with bootprints following a path below the break. The four survey panels show how the two routes diverge. The scanner fills the gap with a blue outline and sends the carriage straight ahead. The real carriage is still stranded above the rescue cradle.

[Six views at two zooms](splice-views.json) show the new details on the van, panels and scanner. The original chart, stranded car and raised crossing match pixel for pixel. Inspect [the footpath](footpath-chart.json) and [the rescue cradle](stranded-car.json) from either end of the guided walk. The [original span](fixtures/opal.json) and [winch](winch/winch.json) retain their cues and character masks.

## The opening between two cabinets

Cyan 8 and Amber 1 start 52 metres apart. On a smoothed 360 px display, Amber can already see part of Cyan. Cyan first sees Amber on tick 2 when aiming, or tick 26 when facing the direction of travel. These are pixel measurements. They cannot tell us when a player recognises an opponent.

| Tick at 60 Hz | Closest edge | Clearance across X | Direct shots |
|---|---|---:|---|
| 3 | Southern cabinet | −1.50 mm | Blocked |
| 4 | Southern cabinet | +27.67 mm | Both hit |
| 45 | Northern cabinet | +13.56 mm | Both hit |
| 46 | Northern cabinet | −3.13 mm | Blocked |

In [the room replay](after-opal-contact.json), moving Cyan alone opens the line on tick 4. Moving Amber alone opens it on tick 46. With both moving, all 16 rosters agree across both mark assignments. Of 3,904 independent shots, 2,688 reach the intended opponent and 1,216 miss. No other player takes damage. [The later windows](comparison.json) cover ticks 93–103 and 319–989.

* [Moving players](splice-sight.json) matched across 7,974 paired comparisons. All 504 occupied damaging views show body colour on the intended target. All silhouettes match. Of 94 equipment views with colour differences, seven smoothed views lose one or two contrast pixels, with at least 1,661 still visible. [Paired photographs and crops](photos.json) show the affected areas.
* [At spawn](starts/starts.json), both lead views stay hidden through 24 stance and quality checks. Eight of 126 other standing directions show part of an opponent in both editions. No mask changed. [Moving sightlines](sight.json) match across 92,160 directional samples.
* [The 32 deck walks](after-opal.json) match Fourfold across 31,640 positions. Each team wins 64 races. Four matchups reverse when marks swap. Median deck arrival is 15.892 s for Cyan and 15.675 s for Amber. [Physical checks](opal-return.json) include eight lane returns, 16 cabinet legs, 32 seat and stance returns, four tours and a 45-leg patrol per side. [Four live rooms](opal-rooms.json) cover Classic and Gun Game.

## Other maps and frame costs

Only Opal changed its map revision. [Routes](routes.json), [cover](retained/cover.json), [286 path comparisons](paths.json) and [crossings](crossings.json) cover the full set. Both the [small](tour-320.json) and [wide](tour-1120.json) tours made 72 detour returns. [Sound](audio.json) begins with background and footsteps silent and respects saved choices.

[Twenty fixed Opal views](views.json) retain 136 multi-draw calls and go from 918,510 to 933,024 submitted vertices (+1.58%). Review the [gameplay replay](performance.json) and three 288-frame inspection runs per build ([first](inspection-times.json), [second](inspection-quiet.json), [third](inspection-isolated.json)). Local median changes ranged from −0.1 to +0.2 ms. Desktop scheduling varies. No physical phone was measured.

[Repeat the checks](../../../../context/TECHNICAL.md#splice-checks) using the [native replay guide](../../../qa/OpalArrivals/README.md). The next investigation is [Salt Archive](index.html#18), where Amber wins 68 of 128 races and two starts open within six ticks.
