# Brass · 18 December 2026

**Machine log** lets a visitor read the machine's side of each outpost story. The cargo scanner flags a sealed letter at Coil Market. In Switchyard the route display shows the blocked siding where the evacuation crew hid its cab. At Rosevault the station clock interrupts the feed for a radio call.

Open the [offline album](index.html#23) in a local checkout. Drag the divider or use the arrow keys. Each sector includes the normal machine view, **2×** and both ramp approaches from identical camera positions in Enamel (`d5e92ea`) and Brass. **Crew mark** opens the corresponding human outpost in the earlier album. The ramp photographs include unchanged controls.

![Coil Market inspection panel, Enamel and Brass](detail-23.jpg)

In **Explore world**, choose **Visit front line**. Twelve tours start at a machine. On the other twelve go to **Visit crossing → Visit machine**. Choose **Machine log** and press **2×** for a closer view. The camera lowers at this stop. **Save postcard** uses the display name. **Back to route** restores the previous pose, zoom and clue. [Switchyard on phone](machine-depot-320.png) · [Rosevault on desktop](machine-yerevan-1120.png) · [How to repeat the tests](../../../../context/TECHNICAL.md#brass-checks)

## Switchyard

The [north view](rail-north.jpg) and [south view](rail-south.jpg) show the two joined screens beside the straight rail. Their west edges stayed fixed while their east faces moved 20 cm toward the rail. This leaves 17.5 cm between a centred player and the new surface. Walking and crouching along x = 0 and x = −0.12 matched the original traces in both directions. The interlock inspection keeps its original position and turns 1.44° to face the new centre.

The [server study](switch.json) compared all four exposed pairs walking toward quarter-deck marks, then exchanged their targets. **All four pairs remain visible at spawn.** Across eight runs at 60 Hz, the sum of the initial uninterrupted sight intervals fell from 462 to 380 ticks, a 17.7% reduction. Each pair broke sight 5 to 21 ticks sooner. The first reacquisition times stayed the same. The [128 races](races.json) retained their first contact times and the 64/64 entry split. The study measures scripted movement. It does not predict the outcome of a human match.

## Breakwater and Coil Market

- **Breakwater.** At the tug, a [zinc hatch](hatch-regular.jpg) with [hinge straps and a folding brass pull](hatch-oblique.jpg) marks a stowed pilot ladder. Its highest point is 7 mm above the walkable plane. The [isolated comparison](quay.json) checked 46 views including 17 archived landing views. Changes stayed within the projected hatch and edge allowance. All 22 directed walks matched across 7,031 frames. Thin edges still antialias in motion. [Straight](isolated-regular.png) · [Oblique](isolated-oblique.png)
- **Coil Market.** Removing 67 buried truck faces reduces the model from 1,599 to 1,465 triangles. Across the 20 fixed views this saved 17,496 submitted vertices with multi-draw and 4,440 without it. One reverse-deck 3× view submitted 450 more vertices as the batches shifted. [Isolated checks](coil-rack.json) matched 40 fixed WebGL images, 90 close views including Canvas, 72 actor masks and controls, and the baked shadow. [Front](rack-front.jpg) and [back](rack-back.jpg) matched again in the integrated game.
- **Rosevault.** The generic platform shutter's concrete foot stopped 2 mm above the floor. The foot now reaches the collision base. The cover check now includes shared shutters as well as individually numbered screens.

## Coverage

[Machine positions](machine.json) and [cover positions](cover.json) passed a one-metre forward step on each map. The machine check verified outward-facing art on both sides and compared standing and crouching foreground actors at three detail levels. All 144 visible-pixel counts matched Enamel. [Keyboard at 1120 px](tour-1120.json) and [emulated touch at 320 px](tour-320.json) each exercised 24 machine visits, 24 crew visits, 48 cover returns and 72 district returns. [Audio](audio.json) starts with ambience and footsteps off. Both choices persist separately.

- [384 starts](balance.json), [131 pieces of cover](routes.json), 24 raised crossings and both ground bypasses passed. Eleven of 1,536 opposing pairs keep a direct standing sightline at spawn.
- [286 directed walks](paths.json) on 22 maps preserved 196,022 movement frames. [Crossing tests](crossings.json) covered all maps, both directions and three stances. [Canopy](access.json) passed 128 returns. [Folio](pier.json) passed 176 entrance returns and 34 rail returns.
- [Folio races](races.json) and [Dispatch races](truck-races.json) retained all 768 opening results. The server suite passed 2,368 navigation trips, 31 rooms, 96 deck rays and 22 pulse tests. The [four additional 90-second rooms](encounters.json) used three bots and a stationary host each. All bots moved and used a device. Cinder Library recorded six bot-to-bot impacts in each run and Dyer’s Cut recorded four in each.
- [Lighting](lighting.json), [Canvas fallback](fallback.json) and [static renderer controls](static.json) passed. Over [480 fixed frames](views.json), submissions fell from 25,378,857 vertices to 25,020,027. All 24 sectors submitted fewer vertices in aggregate. Draws held at 7,861. The table includes all integrated changes and shows the total per sector across 20 frames.

| Sector | Machine | Inspect | Approach | Return | Vertex change |
|---|---|---|---|---|---:|
| [Switchyard](index.html#1) | [Rail lock](machine-01.jpg) | [2×](detail-01.jpg) | [First](crossing-01.jpg) | [Return](return-01.jpg) | -9,576 |
| [Parallax](index.html#2) | [Blind interval](machine-02.jpg) | [2×](detail-02.jpg) | [First](crossing-02.jpg) | [Return](return-02.jpg) | -8,772 |
| [Breakwater](index.html#3) | [Tug reserve](machine-03.jpg) | [2×](detail-03.jpg) | [First](crossing-03.jpg) | [Return](return-03.jpg) | -6,660 |
| [Kiln Arcade](index.html#4) | [Casting queue](machine-04.jpg) | [2×](detail-04.jpg) | [First](crossing-04.jpg) | [Return](return-04.jpg) | -14,268 |
| [Rain Gardens](index.html#5) | [Missing tray](machine-05.jpg) | [2×](detail-05.jpg) | [First](crossing-05.jpg) | [Return](return-05.jpg) | -9,468 |
| [Salt Archive](index.html#6) | [Missing record](machine-06.jpg) | [2×](detail-06.jpg) | [First](crossing-06.jpg) | [Return](return-06.jpg) | -17,910 |
| [Tideglass Works](index.html#7) | [Gate fault](machine-07.jpg) | [2×](detail-07.jpg) | [First](crossing-07.jpg) | [Return](return-07.jpg) | -18,996 |
| [Reedline Conservatory](index.html#8) | [Nursery feed](machine-08.jpg) | [2×](detail-08.jpg) | [First](crossing-08.jpg) | [Return](return-08.jpg) | -20,880 |
| [Opal Viaduct](index.html#9) | [Span survey](machine-09.jpg) | [2×](detail-09.jpg) | [First](crossing-09.jpg) | [Return](return-09.jpg) | -21,828 |
| [Cinder Library](index.html#10) | [Index fault](machine-10.jpg) | [2×](detail-10.jpg) | [First](crossing-10.jpg) | [Return](return-10.jpg) | -15,144 |
| [Saffron Tideworks](index.html#11) | [Hoist hold](machine-11.jpg) | [2×](detail-11.jpg) | [First](crossing-11.jpg) | [Return](return-11.jpg) | -17,736 |
| [Cloudbell Conservatory](index.html#12) | [Pressure spike](machine-12.jpg) | [2×](detail-12.jpg) | [First](crossing-12.jpg) | [Return](return-12.jpg) | -14,676 |
| [Kestrel Cableway](index.html#13) | [Stalled car](machine-13.jpg) | [2×](detail-13.jpg) | [First](crossing-13.jpg) | [Return](return-13.jpg) | -20,112 |
| [Spindle Quay](index.html#14) | [Dock carrier](machine-14.jpg) | [2×](detail-14.jpg) | [First](crossing-14.jpg) | [Return](return-14.jpg) | -24,600 |
| [Coalclay](index.html#15) | [Power diversion](machine-15.jpg) | [2×](detail-15.jpg) | [First](crossing-15.jpg) | [Return](return-15.jpg) | -12,192 |
| [Cerulean Lift](index.html#16) | [Lift brake](machine-16.jpg) | [2×](detail-16.jpg) | [First](crossing-16.jpg) | [Return](return-16.jpg) | -14,928 |
| [Dyer’s Cut](index.html#17) | [Water census](machine-17.jpg) | [2×](detail-17.jpg) | [First](crossing-17.jpg) | [Return](return-17.jpg) | -14,364 |
| [Ink Junction](index.html#18) | [Print embargo](machine-18.jpg) | [2×](detail-18.jpg) | [First](crossing-18.jpg) | [Return](return-18.jpg) | -5,232 |
| [Frostwheel](index.html#19) | [Press cycle](machine-19.jpg) | [2×](detail-19.jpg) | [First](crossing-19.jpg) | [Return](return-19.jpg) | -15,024 |
| [Resonance](index.html#20) | [Carrier loop](machine-20.jpg) | [2×](detail-20.jpg) | [First](crossing-20.jpg) | [Return](return-20.jpg) | -10,176 |
| [Glaze Circuit](index.html#21) | [Reject lane](machine-21.jpg) | [2×](detail-21.jpg) | [First](crossing-21.jpg) | [Return](return-21.jpg) | -13,908 |
| [Rime Ferry](index.html#22) | [Sluice lock](machine-22.jpg) | [2×](detail-22.jpg) | [First](crossing-22.jpg) | [Return](return-22.jpg) | -13,392 |
| [Coil Market](index.html#23) | [Parcel hold](machine-23.jpg) | [2×](detail-23.jpg) | [First](crossing-23.jpg) | [Return](return-23.jpg) | -22,440 |
| [Rosevault](index.html#24) | [Clock echo](machine-24.jpg) | [2×](detail-24.jpg) | [First](crossing-24.jpg) | [Return](return-24.jpg) | -16,548 |

## Full room

A [Coil Market replay](performance.json) followed one recorded player and 15 bots. Each quality setting ran twice, comparing ordinary draws with multi-draw on the same Brass build at 800 × 450. Sampled scene pixels, actor IDs and depth masks matched. Wall times include WebGL completion and depend on the machine and concurrent workloads.

| Detail | Ordinary p50 / p95 (ms) | Multi-draw p50 / p95 (ms) |
|---|---:|---:|
| High | 1.5 / 8.5 | 1.9 / 6.6 |
| Balanced | 1.1 / 4.4 | 1.0 / 4.9 |
| Low | 0.9 / 4.3 | 1.0 / 5.6 |
