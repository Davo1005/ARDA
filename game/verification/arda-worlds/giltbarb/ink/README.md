# Ink Junction · Three ink wells

Explore [Ink Junction](http://127.0.0.1:5081/?world=melbourne). Choose **Find the bird**. Enter through **South face → Left sheet** or **North face → Right sheet**, then **See mark → Three → On air → Hand press**.

The middle well is red. Gold starts the print. A tap can cross to a neighbour on a short screen. Use the labelled buttons to pick a colour directly. To tap the artwork, try **2×** on narrow portrait screens. On short landscape screens try **Expand**. Leave expanded view to see the retry controls.

| Touch viewport | Normal 1× spacing | Normal red selections | Expanded 1× spacing | Expanded red selections |
| --- | ---: | ---: | ---: | ---: |
| [320 × 568](320-1x.jpg) | 38.027 px | 8 / 12 | 40.388 px | [8 / 12](expanded-320-1x.jpg) |
| [390 × 844](390-1x.jpg) | 47.206 px | 12 / 12 | 49.567 px | [12 / 12](expanded-390-1x.jpg) |
| [568 × 320](568-1x.jpg) | 13.624 px | 4 / 12 | 43.851 px | [12 / 12](expanded-568-1x.jpg) |
| [720 × 360](720-1x.jpg) | 19.903 px | 4 / 12 | 52.366 px | [12 / 12](expanded-720-1x.jpg) |

Each row combines both entrances, two zoom levels and three actual taps at 0, +21 and −21 CSS pixels horizontally from the centre of the red well. The projection uses the canvas width, height, eye, camera distance and ink positions. The [ordinary](taps.json) and [expanded](expanded.json) samples cover 96 taps with Chrome touch emulation. All 32 centre taps selected red. In the two landscape sizes 16 of the 24 ordinary taps selected another colour. All 24 expanded taps hit red. At 320 × 568 the 1× view still selects a neighbour even when expanded.

Next, try keeping at least 44 px between adjacent wells in the ordinary view, with both outer wells and the brass handle visible. Retain the current poses, both entrances, direct buttons, ink retries, reduced motion, proof and saved return. Compare against [the existing hand press](../../imprint/README.md). No Ink Junction game files changed in this release.

Verify both recordings with `python -B game/qa/giltbarb_ink.py verify`. For fresh captures run the following commands from the checkout root with Python Playwright and Chrome.

```powershell
python -B game/qa/giltbarb_ink.py http://127.0.0.1:5081
python -B game/qa/giltbarb_ink.py http://127.0.0.1:5081 --expanded
```
