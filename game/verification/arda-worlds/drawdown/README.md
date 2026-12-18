# Drawdown · Breakwater

[Before and after](index.html) · [Play locally](http://127.0.0.1:5081/?world=harbor) · [Repeat the checks](../../../../context/TECHNICAL.md#drawdown-checks)

The crew pumps water from a tug at the edge of the quay. Follow the red wheel past the gold stack and up the striped hose to the roof. The tank and the cans are down to one orange bar. The machines still have five bright columns of cells.

## Find the water supply

Choose **Skip → Explore world → Visit front line** and start each detour at the water point.

| Detour | 1× on a narrow screen | 2× | Return |
|---|---|---|---|
| Crew mark → Transfer hose | [Tug at the quay](transfer-hose-320-1x.png) | [Red pump wheel](transfer-hose-320-2x.png) | [Water tug](transfer-hose.json) → Back to route |
| Visit crossing → Visit machine → Machine log → Battery feed | [Hose and tank](battery-feed-320-1x.png) | [Two low indicators](battery-feed-320-2x.png) | [Tug reserve](battery-feed.json) → Back to route |

The district postcard is also called Water tug. It keeps its own exit. Only the crew mark opens Transfer hose. At 2× the Battery feed lens rises by 2.1 m. The top of the tank and the bottom of the bank leave the frame, with the indicators still in view. The player stays on level ground. Both detours preserve the previous pose, clue and zoom. Compare the [stern](transfer-hose-1120.jpg) and [tank](battery-feed-1120.jpg) on a wide screen.

## What changed

[Postmark](../postmark/README.md) at `7be30ca` is the baseline. The western apron had disconnected sloping strips above the stone. [Across the landing](webgl-quay-1.jpg) shows the new mooring posts, hanging line and continuous coping. The [life ring locker](webgl-locker-2.jpg) now has two brass fastenings. Check the [dial and cans](webgl-crew-1.jpg) and the [roof gauge](webgl-tank-2.jpg) against the machine panel.

- [56 comparison plates](breakwater.json) cover 14 views at 1× and 2× on WebGL and Canvas. Three detail settings give 168 feature samples. The wide crew view shows the needle, while 2× frames the cans. The close roof and wide quay inspections also use raised lenses. All 108 standing and crouching silhouette trials at the cart, locker and cell bank retained identical masks. All four measured mesh bounds match.
- [Four Breakwater circuits](breakwater-return.json) each cover 30 directed walks, the two shed doors, both sides of the 0.54 m pilot landing, the 0.8 m crossing and the ground route. No bot needed a second plan in 42 legs. One-second pushes at the water rail and quay limits stopped at 14.55 m from the centre. [Breakwater](sight.json) and [Coil Market](mail-sight.json) each kept all 92,160 moving sight samples.
- [Coil Market](coil-cost.json) omits ten buried faces and groups sorter parts by finish. The 56 image pairs, 168 raw frames, 68 depth comparisons, 108 actor trials and baked shadow match. [Both teams](coil-return.json) retained their routes.

## Cost at the same 20 views

| Map and submission path | Vertices before → after | Calls before → after |
|---|---:|---:|
| Breakwater with multi-draw | 825,042 → 867,258 | 151 → 151 |
| Coil Market with multi-draw | 2,182,305 → 2,180,001 | 779 → 761 |
| Coil Market without multi-draw | 2,492,385 → 2,490,657 | 1,309 → 1,298 |

[Matched cameras](views.json) show 42,216 more submitted vertices on Breakwater. The next cost review will check buried joints in the quay and hose. Switchyard and Cinder Library share the updated folio module. Their measured submissions were unchanged. The [static renderer comparison](static.json) matched 20 views per map.

The [16-seat replay](performance.json) compares the two submission paths on Drawdown at 800 × 450. Local median / 95th percentile frame times with multi-draw were 1.1 / 2.5 ms on high, 1.0 / 2.14 ms on balanced, 0.9 / 2.34 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

## All 24 maps

[Crossing both ways](crossings.json) at three speeds or stances passed all 144 trips. [Recorded paths](paths.json) retained 196,022 matching frames over 286 directed walks. [Spawn checks](balance.json) retained 11 visible pairs out of 1,536. The [layout](routes.json) keeps all 132 cover positions. The two opening suites cover [384 races](races.json) and [another 384](truck-races.json). The attached gameplay check covers 2,368 navigation trips and 31 bot rooms. [Encounter samples](encounters.json) use bots. Human match balance remains unmeasured.

[Touch at 320 px](tour-320.json) and [keyboard at 1120 px](tour-1120.json) each visited 72 stops and 48 cover approaches. [Lighting](lighting.json), [Canvas](fallback.json) and [audio](audio.json) passed. Ambience and local steps start muted and remember the player’s choice in that browser.
