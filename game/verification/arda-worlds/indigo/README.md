# Indigo · Dyer’s Cut

[Open the offline album](index.html) · [Play locally](http://127.0.0.1:5081/?world=marrakesh) · [Start on another computer](../../../../context/START-HERE.md)

Choose **Skip → Explore world → Visit front line → Visit crossing → Cover view → Nine diamonds → 2×**. Six large diamonds flank the heron. The three small ones at its feet turn up again on the far side of the screen.

![Three jars in the alley, two seals visible and one wrapped in indigo](webgl-after-knot-2x.png)

| Stop | What to look for |
|---|---|
| [Nine diamonds](webgl-after-diamonds-2x.png) | A drop hangs from the heron’s bill. The three diamonds sit between the reeds. |
| [Indigo knot](webgl-after-knot-2x.png) | Follow the copper from each stopper. The dyers hid the seal on the left jar under a piece of the same cloth. |
| [Wash line](webgl-after-wash-2x.png) | Use 2× to look up at the scanner. It sees two drops and records an empty space for the third. |
| [Cut wire](webgl-after-wire-1x.png) | The reader on the terrace has a broken contact. The gold stitches mark the edges of the path. |
| [Tank gauge](webgl-after-tank-2x.png) | The tanks stand at different levels. The machine repeats the two solid drops and the hollow one. |

**Dyed screens** restarts the circuit. **Other side** reverses it. **Back to route** restores the crossing with its original camera, clue and zoom. The [ten pairs](panels.json) use matching camera positions in Switchback (`a7ef2930`) and Indigo. See the controls on [emulated touch](visit-diamonds-320.jpg) and [desktop](visit-knot-1120.jpg).

## What the checks found

- In [WebGL and Canvas](indigo.json), the jar seals, knots, heron, drop and terrace contacts passed all 72 detail checks at two magnifications and three quality levels. The report also includes 84 paired views, 252 feature checks and 108 actor masks. Compare the [cloth from the side](webgl-fringe-2.jpg) with the [jars in Canvas](canvas-after-knot-2x.png).
- The [native walks](dyer-return.json) matched [Switchback](dyer-earlier.json). Both teams completed the six stops standing and crouched. The tests covered nine doors from all 16 starting seats in both stances and two 43-turn bot patrols.
- The [occupied starts](dyer-sight.json) matched across 3,072 comparisons at 360 × 204 and 800 × 450. At each size and quality, 20 of 512 cases retained some visible pixels. The 384 nearby comparisons included 19 partial silhouettes per size and quality. The [92,160 moving samples](sight.json) found no new exposure or obstruction.
- **Some starting angles remain exposed.** The [stationary shots](damage.json) produced 1,424 hits in 124,696 accepted shots in each build. Every damaging case matched the previous build. This finite sweep cannot rule out other angles.
- In [12 paired rooms](dyer-bot-rooms.json), all 36 bot runs included movement and 35 included firing. The same 70 hits between bots and 100 hits on the stationary host occurred in both builds. The [clock trials](contact.json) reproduced the [earlier](contact-earlier.json) variation between two and three shooters. [Four additional 90-second rooms](dyer-rooms.json) covered both modes.

## All 24 worlds

Only Dyer’s Cut changed revision. The other 23 worlds retained identical images from both [approaches](crossings.json). Each [desktop](tour-1120.json) and [touch](tour-320.json) tour restored 72 detours. The [shared controls](tours.json) also passed in Cerulean Lift. All 3,456 opening comparisons and [286 walks covering 196,788 frames](paths.json) matched the previous build. [Audio checks](audio.json) confirmed a quiet start, separate saved preferences and a silent return to the waiting room.

The [five fixed views](views.json) in Dyer’s Cut stayed at 479 draw calls. Submitted ranges rose from 830 to 835 and submitted vertices fell from 707,988 to 701,040. The [replay](performance.json) compares two rendering paths within Indigo. The fixed views gave identical pixels with individual draws and multi-draw. [Static views](static.json), [lighting](lighting.json) and [Canvas fallback](fallback.json) cover all 24 worlds. The tests used local Chrome and emulated touch. Physical handset performance remains untested.

[Run the checks](../../../../context/TECHNICAL.md#indigo-checks) · [Next task](../../../../tasks/engineering/city-exploration.md#next-in-line) · [Switchback album](../switchback/index.html)
