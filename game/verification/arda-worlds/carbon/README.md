# Carbon · Ink Junction

[Compare 48 image pairs](index.html) · [Play the district](http://127.0.0.1:5081/?world=melbourne) · [Repeat the tests](../../../../context/TECHNICAL.md#carbon-checks) · [Previous release](../ember/README.md)

The printers left a warning under the platen. A red diamond between wings connects that sheet to the three shutters in the lane. The gold edge marks the last hand-fed copy. Across the crossing the AI controls the two reels on the relay and the loudspeakers below the clock. The antenna stands outside the playing area. The speakers add no sound.

## Two ways to explore

Start at **Explore world → Visit front line**. The two shortcuts preserve a moved or magnified camera independently.

| Route | What to look for | Return |
|---|---|---|
| Machine log → [On air](on-air-1120.jpg) | Amber lettering and the brass mouths of both horns | Print embargo |
| Visit crossing → Visit outpost → Crew mark → [Delivery lane](delivery-lane-1120.jpg) | The handwheel, gold edge and antenna beyond the arcade | Last edition |

[Delivery lane](delivery-lane.json) moved back 3.65 m after the first 2× framing cut off the flywheel. At normal zoom, the distant relay appears through the gap. [On air](on-air.json) keeps the whole lamp and both horn centres visible on a [288 × 145 phone canvas](clock-phone.json). At [2×](clock-phone-2x.png) the upper rims fall outside the frame. [Normal zoom](clock-phone-1x.png) shows the complete horns.

## Evidence and limits

- [Four physical circuits](ink-return.json) cover both teams standing and crouched. Each includes seven signed stops, both directions on the raised and ground lanes, the tram fixtures, two archived walks in both directions and both new detours. The visitors returned within 2 mm of spawn without replanning.
- [Twelve viewpoints](ink-press.json) at two zooms, three detail settings and two rendering paths produced 144 feature views. All 72 standing and crouched WebGL actor masks matched Ember. [Moving sight](sight.json) kept every position and visibility result in 92,160 samples.
- [Coalclay’s corner](coalclay-turn.json) reproduced the crouched test walker’s stall at the gate. Its intermediate targets now leave 6 mm of clearance where needed. The [four archived circuits](coalclay-return.json) used no recovery plans. All twelve trials using the game’s standing bot steering passed through the arch. The ten unblocked runs used one plan each. Both 84-tick holds triggered a successful second plan. Player physics and bot steering are unchanged.
- [Kiln geometry](kiln-cost.json) shares positions on the four vessel reliefs, reducing stored points from 1,584 to 700. Five hidden faces saved 366 submitted vertices over 20 views on each WebGL path. All 96 close images, 40 static images, 144 actor masks and the baked shadow matched. [Coalclay visibility](coalclay-sight.json) also matched in 92,160 samples.

## Across 24 maps

The shared dressing code advances every map revision. Only Ink Junction and Coalclay changed [fixed-view submissions](views.json). The new press, clock and studio together add 54,138 multi-draw vertices and ten draw calls over 20 views. The [16-seat replay](performance.json) compares two drawing paths on the same build at 800 × 450. With multi-draw the local 95th percentile times were 1.50 ms on High, 1.70 ms on Balanced and 1.80 ms on Low. See [static rendering](static.json), [lighting](lighting.json) and [fallback](fallback.json).

[Routes](routes.json) cover 384 spawns and 132 cover entries. [Crossing checks](crossings.json) include 144 traversals. The [recordings](paths.json) retained 196,022 movement frames over 286 walks. [Mobile](tour-320.json) and [desktop](tour-1120.json) each visited 48 cover approaches. [Audio](audio.json) starts with background and steps silent and restores the saved mix.

[Bot checks](races.json) covered 2,368 trips and 31 rooms. [Additional races](truck-races.json) and [encounters](encounters.json) exercise separate controls. The results leave human match balance unmeasured.
