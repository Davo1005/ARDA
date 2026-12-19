# Fourfold · Rosevault

[Open the album](index.html) or [step through first contact](step.html#sight) locally after checkout. Both viewers use relative files. The album pairs six station angles at two zoom levels, then shows both approaches across 24 worlds. Use the contact viewer to switch Cyan seats, exchange marks, remove individual players and compare the camera with the recorded damage recipient. The viewers ran at 1120 and 320 CSS pixels in Chrome. The phone view used emulation.

## Follow the porters

The porters keep a brass key by the radio and stamp its four lobes into the red chest below it. At 2× the crouching camera can still read the lower stamp. The platform relay has the matching recess. Across the line, the machine has pulled one orange petal out of its copy. Five guide hints connect these details. [Twelve photo pairs and material checks](fourfold-views.json) cover both renderers and three quality levels. The props keep their original bounds. Only Rosevault changed its map revision against Broadsheet (`64c9400d`).

## Who can see the opening?

* In a duel, C1 and C5 can each exchange hits with A7 on tick 1. In the occupied room both Cyan shots reach A3 on ticks 0–20. From C5, C1 obscures A3 for all 21 ticks and A7 for another five. The first visible A7 pixels appear on tick 26. The room skips teammates when resolving damage. [Shot records](after-rosevault-contact.json) cover 1,952 accepted shots in four roster configurations. [Camera comparisons](fourfold-sight.json) cover 15,480 paired samples. [Photos](photos.json) include the individual removals.
* **Open issue.** The [all-centres check](damage.json) remains red. Both editions record 456 damaging samples, 228 from each Cyan start. No damage moved to another player or appeared in a new sample. The [west approach](west.json) passes with zero remaining hits there. This release preserves the existing collision and firing rules.
* [The same 32 walks](comparison.json) match across 12,354 frames. The middle Cyan walks reach the ramp 19.5 ticks later and spend 35.5 fewer ticks climbing. That puts the median at 6.542 s against 6.808 s for Amber. Both teams win 64 of 128 races. See [route returns](rosevault-return.json) and [four live rooms](rosevault-rooms.json) for doors, stances, patrols, bots and devices.

## Regression checks

[Starting slots](routes.json), [cover](retained/cover.json), [crossings](crossings.json), [recorded paths](paths.json) and the race reports span 24 maps. The [narrow](tour-320.json) and [wide](tour-1120.json) tours each made 72 detour returns. [Sound](audio.json) starts with background and footsteps silent and restores player choices.

[Render counts](views.json) hold at 645 draws in Rosevault. [Fixed replay](performance.json) and the [first](inspection-times.json), [second](inspection-quiet.json) and [third](inspection-isolated.json) station measurements are local desktop timings. Scheduling and GPU load vary between runs. [Repeat the checks](../../../../context/TECHNICAL.md#fourfold-checks) with the [native replay guide](../../../qa/RosevaultArrivals/README.md).

Next, inspect the two tick-4 starts at [Opal Viaduct](dispatch-races.json) from C8 and A1 with the same separation of camera visibility and room hits.
