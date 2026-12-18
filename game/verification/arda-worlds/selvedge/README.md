# Selvedge · Spindle Quay

[Open the comparison album](index.html) · [Visit the quay locally](http://127.0.0.1:5081/?world=cape-town) · [Repeat the checks](../../../../context/TECHNICAL.md#selvedge-checks)

The sailmakers need fresh water. They have copied the twin sails from a shipment of spare canvas onto three water sacks. The dock scanner shows the sails beside a green tick. Across the harbour, the original cargo is still hanging from the gantry.

## Follow the shipment

Choose **Skip → Explore world → Visit front line**. Start each route at the signal relay.

| Route from the relay | At 1× | At 2× | Return |
|---|---|---|---|
| Machine log → Crane sling | [Gantry and load](crane-sling-320-1x.png) | [Cream stripe and twin sails](crane-sling-320-2x.png) | [Dock carrier](crane-sling.json) → Back to route |
| Visit crossing → Visit outpost → Crew mark → Sail patches | [Three water sacks](sail-patches-320-1x.png) | [Stitched patches](sail-patches-320-2x.png) | [Twin sails](sail-patches.json) → Back to route |

Compare the [machine display](webgl-machine-2.jpg) with the [crate badge](webgl-crew-1.jpg). Two unequal triangles appear on both sides of each sack, under the diagonal straps. The [hoist trace](webgl-relay-2.jpg) stays visible next to the scan. The [cargo inspection](crane-sling-1120.jpg) raises the 2× camera to the sling. The walking route returns to the same ground position.

## Quay and visibility

[Lamplight](../lamplight/README.md) at `a08fd38` is the baseline. Grey slabs and pale lane markings lead to the [timber crossing](webgl-approach-1.jpg). An early surface overlay raised the rendered feet at the water point. The final paving is decorative, stops short of the market and leaves the boards and original support heights intact. Narrower cloth edges preserve the view past the straps.

[56 paired photographs](spindle.json) cover 14 angles, two zoom levels and two renderers. Across 168 visibility checks the six sails remain separate at the water point, and the scanner shows a single pair. At the crane the inspection view retains the design, straps and cargo. All 108 standing and crouching comparisons kept identical actor masks. Both covers, the cutter and the gantry retain their bounds.

## Movement and contact

- [Four circuits](spindle-return.json) cover both teams and stances, six interiors, 136 directed walks, 40 ramp, boardwalk and bypass traversals, and 224 additional door round trips. Production bots completed 70 legs without replanning. All 256 directed spawn checks stayed protected from sight and fire.
- [128 Spindle Quay races](relay-races.json) split first entry evenly. Both sides arrived first 64 times. Median contact stayed at 5.192 seconds. These are bot results. Human matches remain unmeasured.
- [Spindle Quay](sight.json) and [Kestrel Cableway](cable-sight.json) retained all 92,160 moving sight samples each. The [cableway tests](kestrel-return.json) also cover the rescue stops and boarding plates.

## Rendering cost

[Twenty matched views](views.json) record geometry submitted across each map.

| Scene | Vertices before → after | Calls before → after |
|---|---:|---:|
| Spindle Quay with multi-draw | 1,154,007 → 1,182,837 | 484 → 491 |
| Kestrel Cableway with multi-draw | 859,986 → 859,566 | 217 → 217 |
| Kestrel Cableway without multi-draw | 945,810 → 945,390 | 445 → 445 |

The quay gained 28,830 submitted vertices, 11 ranges and seven calls. Switchyard shares the crane and cableway module and retained its submission totals. The [Kestrel ridges](kestrel-cost.json) use 162 source positions for 208 triangles, down from 624 positions. Two concealed runner tops were removed. All 56 pairs, 168 raw frames, 68 depth comparisons, 108 actor trials and the baked shadow matched.

The [16-seat replay](performance.json) compares the two submission paths on Selvedge at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.9 / 2.5 ms on high, 0.9 / 1.6 ms on balanced, 0.9 / 1.9 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

## Across all 24 maps

[Both directions](crossings.json) passed 144 crossing trips. [286 routes](paths.json) preserved 196,022 motion frames. [132 cover positions](routes.json) and the [11 exposed spawn pairs out of 1,536](balance.json) stayed unchanged. The [opening](races.json) and [relay](relay-races.json) suites each compared 384 races. Gameplay checks covered 2,368 navigation trips and 31 bot rooms.

The [320 px](tour-320.json) and [1120 px](tour-1120.json) tours each cover 72 stops and 48 cover visits. [Lighting](lighting.json), [static rendering](static.json), [Canvas](fallback.json) and [audio](audio.json) passed. Ambience and local steps start muted. The browser remembers the player’s choices.
