# Dyer’s Cut · The jar at 1×

In [Dyer’s Cut](http://127.0.0.1:5081/?world=marrakesh), choose **Find the forgery → Hidden jars → Dyed screens → Water census → Census lens**. Try **Notched**, then repeat with **Smooth → See original**. Open **Field journal** and turn off the magnifier. The gold ring at the foot of the feather meets the lower edge.

| Touch view | Amberfold | Private trial |
| --- | --- | --- |
| Full screen at 320 × 568 | [Installed](installed-webgl-320-open-320.jpg) | [Journal visible](trial-webgl-320-open-320.jpg) |
| Saved WebGL postcard | [Installed](installed-webgl-320-jar.png) | [Journal visible](trial-webgl-320-jar.png) |
| Saved Canvas postcard | [Installed](installed-canvas-320-jar.png) | [Journal visible](trial-canvas-320-jar.png) |

## DYER-JAR-TOUCH

Keep the existing 1× pose and aspect checks. In the [rendered eye adjustment](../../../../work/full-game/PrismYard.Server/wwwroot/client.js), also allow the existing 55 mm drop when the journal is open and the panel is outside expanded mode. Expansion hides the journal with CSS while its `hidden` property can remain false. The trial replaced only the final pointer test in the browser.

```js
(finePointer.matches || (!element("field-journal").hidden &&
  !inspectionPanel.classList.contains("expanded-view")))
```

This recovered all 14 portrait views identified in [Seedrise](../../seedrise/jar/README.md#touch-trial). At each, 13 of the 98 inlay vertices originally fell below the canvas. All 98 now fit. The [driver](../../../../qa/amberfold_jar.py) projected the mesh through the lens and eye observed at draw time. Negative margins indicate cropping.

| Emulated portrait | Views | Installed bottom margin | Trial bottom margin |
| --- | ---: | ---: | ---: |
| 320 × 568 WebGL and Canvas, 360 × 640 and 375 × 667 WebGL | 8 | −0.795 px | 1.054 px |
| 390 × 844 WebGL | 2 | −2.628 px | 3.486 px |
| 420 × 660 and 421 × 660 WebGL | 4 | −1.064 px | 1.411 px |

The [146 paired observations](tour.json) include 58 at 2×, 24 expanded, 24 with the journal closed and 38 desktop views. Those groups overlap. Every difference in the main trial was confined to the rendered eye and projected margins at 1× with a visible journal on touch. The saved camera, horizontal field and controls stayed fixed. All six filters retained their counts. **Walks** survived rotating and walking. Moving at least one metre cleared the adjustment. Both answers, the walk and a direct close returned to the original camera. Each 1× postcard matched its canvas and the downloaded journal copy. The two desktop PNG files matched byte for byte.

## A separate landscape problem

At 568 × 320 the journal pushes the whole picture below the viewport. Compare the [installed page](installed-webgl-320-open-568.jpg), [eye adjustment alone](trial-webgl-320-open-568.jpg) and [two-column layout](compact-568.jpg). The eye adjustment fixes the canvas crop but leaves the controls and frame at the same positions.

The [second trial](compact.json) tested a two-column layout on both answers at both zooms in WebGL. Outer overflow fell from 177, 137 and 122 px to zero at 568 × 320, 640 × 360 and 667 × 375. All 12 frames cleared the bottom by at least 1.377 px. Keep this layout separate from the portrait fix. It changes the field of view at 2×. Check journal scrolling and all filters on physical screens with safe-area insets before adopting it. The expanded 1× landscape view at 568 × 320 retains its existing 2.615 px crop in the main trial.

## Repeat

Python 3.10 or newer can verify the [recorded observations](records.json.gz) with `python -B game/qa/amberfold_jar.py verify`. With Playwright, Pillow and Chrome installed, run `python -B game/qa/amberfold_jar.py capture --url http://127.0.0.1:7294` against Amberfold. The browser uses emulated touch. Only `seal` replaces this folder’s evidence from `.local-check/amberfold-jar`. No game file changed.
