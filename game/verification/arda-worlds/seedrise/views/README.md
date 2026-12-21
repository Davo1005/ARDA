# Glaze Circuit · Planting from both sides

[Open the album](../index.html) or [see the public tour](../story/README.md). At each inspection camera compare the original planted bowl, the newly joined bowl and the planted result. The [measurements](views.json) use both faces, three headings, two zoom levels and three rendering settings.

| Centred 2× render | Pinroll | Joined | Sown | Strong pixels removed |
| --- | --- | --- | --- | ---: |
| 288 px front | [Earlier](before-smooth-repair-2-centre.webp) | [Soil](joined-smooth-repair-2-centre.webp) | [Shoots](grown-smooth-repair-2-centre.webp) | 1869 |
| 288 px back | [Earlier](before-smooth-grow-2-centre.webp) | [Soil](joined-smooth-grow-2-centre.webp) | [Shoots](grown-smooth-grow-2-centre.webp) | 366 |
| WebGL 800 front | [Earlier](before-webgl-repair-2-centre.webp) | [Soil](joined-webgl-repair-2-centre.webp) | [Shoots](grown-webgl-repair-2-centre.webp) | 20109 |
| WebGL 800 back | [Earlier](before-webgl-grow-2-centre.webp) | [Soil](joined-webgl-grow-2-centre.webp) | [Shoots](grown-webgl-grow-2-centre.webp) | 6323 |
| Canvas 640 front | [Earlier](before-canvas-repair-2-centre.webp) | [Soil](joined-canvas-repair-2-centre.webp) | [Shoots](grown-canvas-repair-2-centre.webp) | 12592 |
| Canvas 640 back | [Earlier](before-canvas-grow-2-centre.webp) | [Soil](joined-canvas-grow-2-centre.webp) | [Shoots](grown-canvas-grow-2-centre.webp) | 3688 |

Each strong pixel changes by 32 or more levels in at least one RGB channel. The small diagnostic frames use rounded heights of 140 and 122 pixels. Public controls occupy slightly different heights. All six centred 2× comparisons agree with the [earlier study](../../pinroll/bowl/README.md). The close view crops the tips on the front face. The public sowing step uses the other face.

The two scenes share every remaining face in order. The difference consists of 20 triangles per side, ten in each green. All 36 original pictures match the planted result pixel for pixel. Returning to the joined scene repeated all 36 soil views. The [driver](../../../../qa/seedrise_views.py) compares other scene elements after removing the server origin from texture URLs.

Repeat with `python -B game/qa/seedrise_views.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7288 --folder .local-check/seedrise-repeat` using the [two versions](../README.md#repeat).
