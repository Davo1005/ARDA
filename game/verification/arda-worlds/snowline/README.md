# Snowline · Frostwheel

[Open the offline album](index.html) · [Play locally](http://127.0.0.1:5081/?world=montreal) · [Start on another computer](../../../../context/START-HERE.md)

Choose **Skip → Explore world → Visit front line → Visit crossing → Cover view → Wheel trail**. The medics’ wheel faces across the road. Once you turn toward the market you see the narrow end of the chest. Follow the white crosses and gold arrows from there.

![A bicycle carries a red medical parcel past snow-covered peaks](webgl-after-bike-2x.png)

| Stop | What to look for |
|---|---|
| [Wheel trail](webgl-after-trail-1x.png) | Three crosses follow the curb toward the stairs. The gold arrows point toward the yard. |
| [Medic bike](webgl-after-bike-2x.png) | Use 2×. The wheel from the blankets appears twice on the bicycle carrying dressings to the medics. |
| [Press plate](webgl-after-press-2x.png) | Across the market entrance, the gold wheel becomes a pivot. The machine has taken over the wheel press. |
| [Gold treads](webgl-after-treads-1x.png) | Ten painted steps lead up to the first landing. The two marked edges leave the middle clear. |
| [Jammed die](webgl-after-die-2x.png) | Look for the four empty moulds beneath the crooked die. Compare them with the picture by the market door. |

Choose **First aid** to return to the chest, **Other side** to reverse the approach or **Back to route** to restore the crossing, clue and zoom. [Ten image pairs](panels.json) compare Indigo (`336e52ef`) with Snowline from matching positions. The album includes [Canvas](canvas-after-trail-1x.png), [touch](visit-bike-320.jpg) and [desktop](visit-press-1120.jpg) views. On a small screen, choose **Scenic view** to enlarge the picture.

## Movement and cover

- The [continuous walks](trail.json) follow the road from the chest, turn up the first flight in three lanes and take a separate route through both market doors and both workshop doors. All four paths ran in both directions at walking, crouching and sprinting speeds. All 12,212 frames matched, including ten treads and the 1.6 m landing on every stair run.
- The [native team circuits](frost-return.json) matched [Indigo](frost-earlier.json) in both stances. Both bot patrols completed 11 turns. In [12 paired rooms](frostwheel-bot-rooms.json) all 36 bots moved and fired. All 177 hits between bots and 30 hits against the stationary host matched in sequence.
- All [167,424 sampled shots](frostwheel-opening-damage.json) at occupied starts missed in each build. The [moving checks](sight.json) found no changes to visibility or position in 92,160 samples.
- At 360 × 204 and 800 × 450, all [3,072 starting comparisons and 384 nearby comparisons](frostwheel-sight.json) matched across three detail levels. Each level kept 37 partially visible players in the smaller view and 38 in the larger one among the 64 nearby cases. [Equipment checks](frostwheel.json) cover 48 paired images, 144 feature views and 72 actor masks. These tests use controlled fixtures and local Chrome. Touch was emulated. Physical handset performance remains untested.

## Across the 24 worlds

Only Frostwheel changed revision. The other 23 maps retained identical images from both [approaches](crossings.json). The [desktop](tour-1120.json) and [touch](tour-320.json) tours each restored 72 detours. The [shared tour controls](tours.json) also passed at Dyer’s Cut. All 3,456 opening comparisons and [286 directed walks](paths.json) matched Indigo. [Audio checks](audio.json) confirmed quiet ambience and footsteps at first launch, independent saved settings and a silent return to the waiting room.

Across [five fixed views](views.json), Frostwheel held at 308 draw calls. Submitted ranges rose from 727 to 732 and vertices from 826,377 to 845,145. The [replay](performance.json) compares individual draws with multi-draw within Snowline and found equal pixels at the fixed cameras. [Static views](static.json), [lighting](lighting.json) and [Canvas fallback](fallback.json) cover all 24 maps.

[Run the checks](../../../../context/TECHNICAL.md#snowline-checks) · [Next task](../../../../tasks/engineering/city-exploration.md#next-in-line) · [Indigo album](../indigo/index.html)
