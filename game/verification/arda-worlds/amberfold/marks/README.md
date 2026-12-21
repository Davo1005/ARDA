# Rosevault · The sorter’s key

The porters carved a hollow flower into their radio key. The sorter caught its fourth petal under the arm. The [material assignment](../../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/yerevan/fourfold.js) gives that petal the same orange as the indicator lamps. All eight border segments remain in place on both faces. The three attached petals, opening, radio, keys and ticket use their original materials.

| View | Earlier | Now | Warm pixels | Bright warm pixels |
| --- | --- | --- | ---: | ---: |
| Default WebGL at 1× | [Before](before-320-webgl-1.webp) | [After](after-320-webgl-1.webp) | 9 → 17 | 0 → 9 |
| Smoothed WebGL at 1× | [Before](before-320-smooth-1.webp) | [After](after-320-smooth-1.webp) | 3 → 21 | 0 → 11 |
| Canvas at 1× | [Before](before-320-canvas-1.webp) | [After](after-320-canvas-1.webp) | 15 → 15 | 0 → 15 |

The [ten comparisons](results.json) use public jaw cameras at both zooms and two widths. A warm pixel has red at least 32 above green, and green at least 16 above blue. Bright means red reaches 160. Omitting the eight marked segments in an isolated browser page yields [pixel coordinates and colours](pixels.json.gz). The released geometry matches the [earlier trial](../../raincurl/rose/README.md) on all ten measurements. Each bounding box held and the count of high-contrast grayscale pixels held or rose.

For the public approach and immediate downloads see the [story](../story/README.md). Two [atlas views](../plates.json) changed on the machine. Assembly arm changed 78 pixels, Clock echo 123. Station clock stayed identical. Use the last three entries under the [key](../index.html) tab to compare the unmodified camera positions.

With Python and Pillow run `python -B game/qa/amberfold_marks.py verify`. To refresh the evidence use Chrome, Playwright and `python -B game/qa/amberfold_marks.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7294` with the respective builds on separate ports.
