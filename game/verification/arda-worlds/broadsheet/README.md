# Broadsheet · Ink Junction

Open the [photo album](index.html) or the [interactive route and sight replay](step.html) from a local checkout. Keep the photographs, `photos/` and `walks.js` next to the two HTML files. Both pages work offline.

## Follow the last edition

A split quill sits above the [press wheel](broadsheet-press-2.png). The proof and the three notices at [Printer’s wall](broadsheet-wall-2.png) carry the same mark. The AI has taken its three pale strokes apart. Look above the yellow waveform on the [seized relay](broadsheet-relay-2.png), then beneath the [ON AIR sign](broadsheet-broadcast-2.png). The winged diamond, gold margin, handwheel, two reels, clock and horns are still visible.

[Delivery lane](broadsheet-delivery-2.png) · [Touch layout](on-air-320.jpg) · [Six matched cameras](broadsheet-views.json) · [Existing artwork checks](fixtures/ink-press.json)

## Compare first sight in all 24 worlds

Use the album’s map selector. Expand **First clear line** to see the 64 pairs of standing seats. Switch the destinations and choose a cell to compare both times. A tick is 1/60 of a second. The table measures when either racer has both direct torso sight and an aimed pulse that can reach the opponent. The camera may be looking elsewhere.

The [opening data](first-arrivals.json) contains 3,072 distinct comparisons across ten suites. Counting maps that occur in more than one suite gives 3,456. The previous and current results agree for every pairing. The [Ink Junction table](index.html#30) has its earliest line at Cyan 5 versus Amber 7 on both assignments.

## What happens at the gallery

In the [first second](step.html#sight), the line passes 5.484 mm inside the west edge of the gallery on tick 1 and 5.456 mm outside it on tick 2. The distances are measured along X at the north face. The line remains open through tick 115. Holding Amber still delays the opening to tick 22. Holding Cyan still leaves it at tick 2.

| Camera | Aimed at the opponent | Facing along the route |
|---|---|---|
| Cyan 5 | Body colour throughout ticks 0–60 | Throughout ticks 0–60 |
| Amber 7 | Body colour throughout ticks 0–60 | Tick 0, ticks 17–41 and 59–60 |

The [server replay](after-ink-contact.json) tests each aimed shot independently. The duel and full room each accepted 244 commands with 236 intended hits and eight misses. Both directions miss at ticks 0 and 1 and hit at ticks 2–60, on both assignments. The extra 14 people at their spawns intercepted no shots.

The [moving-body report](broadsheet-sight.json) covers 2,928 race observations and 3,864 equipment observations. All 6,792 player outlines match. The 93 local colour differences affect the press and relay. In one smoothed 360 px view, the crouched player moving back past the relay gains one coloured body pixel, from 54 to 55. No observation loses body colour coverage. The [photo index](photos.json) has 92 pairs, including 68 race views. The [25 occupied angles](ink-sightlines.json) and [damage controls](damage.json) also passed.

## Approaches and returns

Cyan uses the south ramp, Amber the north. Cyan wins 63 of 128 races despite reaching the deck 15 ticks earlier at the team median. The middle Cyan paths average 4.929 m longer but lose 1.005 seconds less to reduced movement input and 0.067 seconds less to steering. Swapping the marks changes the winner for C4/A4, C6/A4 and C7/A7. These trials measure access to the crossing.

- [Track comparison](comparison.json) matches all 17,468 positions across 32 walks. Amber 5 records one wall event at tick 66 on each assignment, in each release. Speed stays at 6 m/s. Both walks finish without replanning or losing time to collision.
- [Four street circuits](ink-return.json) cover the two teams standing and crouched. Each team also completed ten autonomous patrol legs with no wall contacts or replanning. [Four room trials](ink-rooms.json) ran for 90 seconds each in Classic and Gun Game.
- [Player sight](sight.json) matches on 92,160 samples. [All 286 paths](paths.json) match across 196,788 frames. [Cover](retained/cover.json), [lighting](lighting.json), [fallback rendering](fallback.json) and [audio](audio.json) passed. Background sound and footsteps start muted. Saved choices survive a reload.
- The [320 px](tour-320.json) and [1120 px](tour-1120.json) checks each returned from 72 detours with camera and zoom restored. Chrome emulated the small screen. A physical phone has yet to be tested.

## Rendering cost

The [20 fixed views](views.json) keep 461 draw calls. Submitted vertices rose from 1,353,798 to 1,369,350, an increase of 1.15%. The [rendering path comparison](performance.json) checks the same scenes with and without multi-draw. The fixed views have identical pixels. The [first](inspection-times.json) and [second](inspection-quiet.json) inspection runs each sampled 288 frames per build with pixel readback. The 95th percentile changed from 11.0 to 10.3 ms, then from 12.0 to 10.9 ms. A [third run](inspection-isolated.json) after the other tests finished measured 8.7 and 8.8 ms. Numbers vary with system load.

[Reproduction instructions](../../../../context/TECHNICAL.md#broadsheet-checks) · [Native tests](../../../qa/InkArrivals/README.md) · [Previous release](../lampline/README.md)
