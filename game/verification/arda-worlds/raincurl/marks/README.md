# Coil Market · Reading the three handles

On the public **Receipt** at 320 CSS pixels the drawing area measures 288 × 136. Each old bend contributed only one strong pixel in the software view at 1×. The [earlier private study](../../quaymark/receipt/README.md) widened the marks, but three bends still depended on diagonal contact. The final print uses a shaft and a shorter return joined along the full upper edge of one tapered base. That keeps the same three faces per handle. The registration number, canopy spacing, gold ribs and perforation line stay fixed.

| Narrow view at 1× | Before, left to right | After, left to right |
| --- | --- | --- |
| Receipt, Canvas | [1 · 1 · 1](before-320-canvas-receipt-1.webp) | [5 · 5 · 5](after-320-canvas-receipt-1.webp) |
| Receipt, WebGL | [5 · 4 · 5](before-320-webgl-receipt-1.webp) | [12 · 11 · 12](after-320-webgl-receipt-1.webp) |
| Post, Canvas | [3 · 3 · 2](before-320-canvas-send-1.webp) | [9 · 10 · 11](after-320-canvas-send-1.webp) |
| Post, WebGL | [3 · 5 · 5](before-320-webgl-send-1.webp) | [13 · 13 · 13](after-320-webgl-send-1.webp) |

The [test](../../../../qa/raincurl_marks.py) renders the two public camera positions and both zooms from the [earlier tour](../../quaymark/receipt/results.json) on both releases. It draws a settled frame, omits only the tip and bend of one stamp at a time in the browser, then requires the unmodified frame to repeat exactly. The long shaft stays visible for all three omissions. The full [delivery runs](../story/README.md) separately check the live controls, animated feed and screenshots.

The [masks](masks.json.gz) record x, y and absolute luminance difference. Each [measurement](results.json) counts changes of 32 or more on the 0–255 scale. In all 48 observations at 320 and 1120, the new footprint grew, had at least five strong pixels, remained separate from the next stamp and could be traversed horizontally and vertically without jumping a gap. This measures ink coverage. Human recognition on a physical phone still needs a playtest.

With Pillow installed, run `python -B game/qa/raincurl_marks.py verify` from the project root. To refresh the evidence, add Playwright and Chrome and run `python -B game/qa/raincurl_marks.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7292` with the corresponding builds on those ports.
