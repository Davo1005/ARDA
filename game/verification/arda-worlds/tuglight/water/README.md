# A signal on glass

[Matched pairs](comparison.json) · [Weather](air.json) · [Previous boat](../../goldtrace/tug/README.md) · [Original trial](../../goldtrace/water/README.md)

The six shipped delivery views reproduce the original trial with three unmodified scripts served from Tuglight. The [capture](../../../../qa/tuglight_water.py) requests those files, checks their digests and drives the public game controls. Its comparison draws the same instant with the flag off, on and off again. The control returns to its original pixels in all twelve pairs. All changed pixel centres stay inside wheelhouse pane 459.

| Viewport | Delivered 1× | Delivered 2× | WebGL pixels 1× / 2× | Canvas pixels 1× / 2× |
|---|---|---|---:|---:|
| 360 × 740 | [Wide](360-water-1x.webp) | [Close](360-water-2x.webp) | 141 / 496 | 118 / 442 |
| 1120 × 900 | [Wide](1120-water-1x.webp) | [Close](1120-water-2x.webp) | 1,216 / 4,635 | 1,454 / 4,986 |
| 1920 × 1200 | [Wide](1920-water-1x.webp) | [Close](1920-water-2x.webp) | 1,931 / 7,411 | 2,291 / 8,105 |

At the middle width, the text layout changes the canvas height from 662 to 738 pixels. Comparing the whole timer-choice image to the delivery image would also measure the resize. The first tab of the [viewer](../index.html) uses the two constant-size pairs. Each postcard matches the game's raw RGBA image above the caption. The saved screenshots use lossy WebP.

The [rain check](../../../../qa/tuglight_air.py) repeats the exposed Transfer hose camera at eight instants from 0 to 17.2 seconds on a 640 × 360 surface. At 1×, rain yields eight distinct backgrounds in each renderer. WebGL changes 411 pixels and Canvas 350. At 2× the game suppresses airborne effects. The background stays fixed and the mark changes 1,505 and 1,372 pixels respectively. All 32 checks return to the control with zero drift.

The [tour](../tour/tour.json) includes the hook, the wrong tank timer, both recoveries, lowering the flag, replay, reduced motion and exit. At a matched render time all 56 non-delivery checks in the [longer sweep](../checks/README.md) agree with Goldtrace.

From the checkout, use Python with Playwright, Chrome and Pillow to verify the saved results.

```powershell
python -B game/qa/tuglight_water.py verify
python -B game/qa/tuglight_air.py
python -B game/qa/tuglight_tour.py
```
