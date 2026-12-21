# Dyer’s Cut · The missing vane

[Play the three-round comparison](index.html) offline. The player chooses the filled feather. Each round changes the render size and randomises which side contains the copy. Use the hint to circle the area to inspect. The [actual AI stamp](../story/after-copy-320.png) is on the receiver. The extra jar in this exercise is a controlled comparison.

The test fills one missing vane only in an isolated browser page. It records the original, the filled control and a fresh rendering of the original. All 24 original views repeated exactly. Sixteen controls on the cart and receiver matched the [Slingpost archive](../../slingpost/notch/README.md) for both real and filled scenes. The [measurements](test.json) count a pixel when at least one channel differs by 32 on a scale of 255 between the original and that build’s filled control.

| Rendering | 1× before → after | 2× before → after |
| --- | ---: | ---: |
| WebGL with antialiasing 288 × 137 | 11 → 13 | 42 → 51 |
| WebGL 360 × 204 | 22 → 23 | 86 → 102 |
| WebGL 800 × 450 | 101 → 116 | 406 → 489 |
| Canvas 640 × 360 | 61 → 73 | 272 → 322 |

The measured area grew in all eight jar views. The [postcard study](../story/README.md) measures the brightness of the neighbouring rims separately. Human recognition still needs a player test.

At the smallest resolution compare the [original](cut-original-smooth-288-2.webp) with the [filled version](filled-original-smooth-288-2.webp). At 800 px compare the [original](cut-original-webgl-800-2.webp) with the [filled version](filled-original-webgl-800-2.webp).

Run `python -B game/qa/giltbarb_notch.py verify` with Python and Pillow. To recapture, replace `verify` with the local Giltbarb URL. Run `python -B game/qa/giltbarb_guide.py` with Chrome and Playwright to repeat the [keyboard, mouse and emulated touch check](viewer.json).
