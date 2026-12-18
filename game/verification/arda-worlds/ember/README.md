# Ember · Coalclay and Rime Ferry

[Open the comparison album](index.html) · [Play Coalclay](http://127.0.0.1:5081/?world=gyumri) · [Reproduce the checks](../../../../context/TECHNICAL.md#ember-checks) · [Lantern](../lantern/README.md)

## The power cut

The potters have packed two repaired jars in the stranded van. Look for the gold seams in the cream and celadon glazes. Across the yard the AI has diverted power to five cells. The instrument panel connects three dark kiln doors to the lit charger. The old return clue and glowing fireboxes conflicted with the outage. The locks, severed wires and snow now tell the same story from both sides.

Choose **Explore world → Visit front line → Visit crossing → Visit machine → Machine log → Cold kilns**. The first bridge camera cropped one door at 2×. Moving 1.22 metres along the deck and adjusting the angle put all three locks in frame. **Power diversion** restores the previous camera, including movement and zoom.

- [Paired images and feature checks](coalclay.json) cover eight viewpoints at 1× and 2×, with WebGL and Canvas. Across three detail settings there are 96 feature views. All 72 standing and crouched WebGL actor masks matched Lantern. The album contains 32 before/after comparisons.
- [Four circuits](coalclay-return.json) checked both teams standing and crouched, all 16 spawns, five equipment stops, seven door crossings, three rooms and two archived routes. All returns finished within 2 mm of spawn. The cyan crouching test walker stopped at (−2.4, 3.1) near the gate while heading to the first route. The test logged one successful replan around the intermediate waypoint. Live bot steering at this exact turn still needs a separate check.
- [Moving sight](sight.json) preserved positions and visibility across 92,160 directional samples. [Cold kilns](cold-kilns.json) passed on touch and keyboard at a height of 1.4 m.

## The market bend

At [Rime Ferry](http://127.0.0.1:5081/?world=stockholm) choose **Visit outpost → Crew mark → Both banks** after the crossing. At 1× the nursery and distant receiver share a frame. At 2× the leaf badge fills the foreground and the trays sit at the edge. **Winter ferry** restores the crew view.

[Four visits](ferry-return.json) covered both teams in both stances. The receiver is visible over the canal barrier. The barrier still blocks a pulse. [Both banks](ferry-banks.json) and the [gate and quay](ferry-tour.json) preserve returns and postcards. All 92,160 [visibility samples](ferry-sight.json) agreed. The [ship and lock](ferry-cost.json) lose 144 buried triangles. The entire shadow map and [24 canal views](ferry-lock.json) match. The outer seam stays because removing it changed three close views.

## Across all 24 sectors

The shared module changes advanced each revision. Only Coalclay and Rime Ferry changed [submissions in the 20 fixed views](views.json). Coalclay adds 47,244 multi-draw vertices and seven draws in total. Rime Ferry saves 4,152 vertices at the same call count. The [16-seat Coalclay replay](performance.json) compared two drawing paths in Ember at 800 × 450. With multi-draw the local 95th percentile times were 1.60 ms on High, 1.59 ms on Balanced and 1.50 ms on Low. [Static scenes](static.json), [lighting](lighting.json) and [fallback](fallback.json) cover every map.

[Routes](routes.json) include 384 starts. [Crossings](crossings.json) cover 144 traversals. [Recorded movement](paths.json) matched all 196,022 frames on 286 routes. [Mobile](tour-320.json) and [desktop](tour-1120.json) each visited 48 cover approaches. [Audio](audio.json) kept the silent start and restored the saved mix. [Bot checks](races.json) covered 2,368 navigation trips and 31 rooms. [Return races](truck-races.json) and [encounters](encounters.json) provide additional controls. Human match balance remains unmeasured.
