# Switchback · Cerulean Lift

[Open the offline album](index.html) · [Play locally](http://127.0.0.1:5081/?world=lisbon) · [Start on another computer](../../../../context/START-HERE.md)

Choose **Skip → Explore world → Visit front line → Visit crossing → Cover view → Porter tile → 2×**. The machine has locked the cable car. Two painted tiles beside the clinic arch show how the porters carry the dressings uphill.

![The blue route up the stairs](webgl-after-steps-1x.png)

| Stop | What to look for |
|---|---|
| [Porter tile](webgl-after-porter-2x.png) | The porter carries a marked bag up three gold steps. |
| [Cable tile](webgl-after-cable-2x.png) | The machine has pressed a red brake shoe against the wheel. |
| [Brake shoe](webgl-after-brake-2x.png) | Find the matching wheel and pin on the relay itself. |
| [Gold steps](webgl-after-steps-1x.png) | Walk uphill from the foot of the stair. Three parcels mark treads 3, 11 and 19. |
| [Upper square](webgl-after-square-1x.png) | Look back down from 3.6 m above the lower market. Follow the blue tiles toward the river. |

**Aid chest** loops back to the supplies. **Back to route** restores the crossing, zoom and clue. **Other side** reverses the circuit. The [ten photo pairs](panels.json) compare Keel (`c2376ea6`) and Switchback from the same positions. They include [the climb without WebGL](canvas-after-steps-1x.png). The [touch](visit-porter-320.jpg) and [desktop](visit-cable-1120.jpg) pictures show the actual controls.

## Walking and cover

- The [stair replay](stairs.json) compared every frame at 60 Hz over all 24 treads. Three lanes, three paces and both directions gave 18 matching runs. The separate right-edge test met the existing lamp at z = 17.43 m. A step 0.8 m toward the middle cleared the post. The lamp, ramp, entrances and walk surfaces stayed in place.
- Both teams completed [four 50-leg walks and two 13-leg bot patrols](lift-return.json) matching [Keel](lift-earlier.json). The [moving sight check](sight.json) found no position or visibility change across 92,160 samples.
- Both releases accepted [167,424 stationary starting shots](cerulean-opening-damage.json) without hitting another seat. In [12 paired rooms](cerulean-bot-rooms.json), all 36 bot runs included movement and firing. The 214 hits between bots and 11 hits against the host matched in sequence.
- At 360 × 204 and 800 × 450, [3,072 start comparisons and 288 nearby comparisons](cerulean-sight.json) matched across three detail levels. The [equipment views](cerulean.json) also check the pulleys, red brake, grille, relief, dressings and step insignia in both renderers. The measurements use local Chrome and emulated touch. Physical phone performance remains untested.

## Across the 24 worlds

Only Cerulean Lift changed revision. All 23 other maps returned identical JPEGs from both [crossing approaches](crossings.json). The [desktop](tour-1120.json) and [touch](tour-320.json) tours each restored 72 detours. The [shared tour controls](tours.json) also passed in Coil Market and Breakwater. All 3,456 opening comparisons and [286 recorded walks](paths.json) matched. The [audio test](audio.json) confirmed that ambience and steps start silent and follow saved preferences.

Across five [fixed views](views.json), Cerulean Lift held at 377 draw calls. Submitted vertices increased from 1,686,498 to 1,731,078. The [fixed-camera replay](performance.json) compares multi-draw with individual draws in Switchback and found equal pixels. [Static views](static.json), [lighting](lighting.json) and [Canvas fallback](fallback.json) cover all 24 maps.

[Run the checks](../../../../context/TECHNICAL.md#switchback-checks) · [Next task](../../../../tasks/engineering/city-exploration.md#next-in-line) · [Keel album](../keel/index.html)
