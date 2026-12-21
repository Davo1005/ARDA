# Dyer’s Cut · The open journal

Follow **Find the forgery → Hidden jars → Dyed screens → Water census → Census lens → Smooth → See original**. Open **Field journal**. The feather, its gold ring and the movement hint now fit on the same desktop screen. Scroll the entries inside the journal. Try **Notched** to see the same framing by the other route.

The change extends the existing fine-pointer [jar layout](../../../../work/full-game/PrismYard.Server/wwwroot/yard.css) to the open journal. The picture gives up height to the controls and the journal. Street width stays fixed. The camera pose and artwork remain unchanged.

| Open journal | Pinroll | Seedrise | Outer scroll before → after |
| --- | --- | --- | --- |
| 1120 × 790, 1× | [Before](before-open-1-1120.jpg) | [After](after-open-1-1120.jpg) | 78 → 0 px |
| 1120 × 790, 2× | [Before](before-open-2-1120.jpg) | [After](after-open-2-1120.jpg) | 78 → 0 px |
| 1280 × 720, 1× | [Before](before-open-1-1280.jpg) | [After](after-open-1-1280.jpg) | 64 → 0 px |
| 1280 × 720, 2× | [Before](before-open-2-1280.jpg) | [After](after-open-2-1280.jpg) | 64 → 0 px |
| 320 × 568, 1× | [Before](before-open-1-320.jpg) | [After](after-open-1-320.jpg) | 0 → 0 px |
| 320 × 568, 2× | [Before](before-open-2-320.jpg) | [After](after-open-2-320.jpg) | 0 → 0 px |
| Guided walks, desktop | [Before](before-walks-1120.jpg) | [After](after-walks-1120.jpg) | 59 → 0 px |
| Guided walks, touch | [Before](before-walks-320.jpg) | [After](after-walks-320.jpg) | 0 → 0 px |

## Findings

- Of [76 open-journal pairs](tour.json), 22 desktop views needed the fix. At both zoom levels **Smooth → See original** previously overflowed by 3–123 px in ten of eleven WebGL sizes. Canvas repeated the issue at 1120 × 790. The other 54 observations matched, including both answers on emulated touch. The panel fits in all 76 current measurements.
- At 1120 × 790 the 2× postcard frame changed from [1044 × 352](before-jar-1120.png) to [1044 × 273](after-jar-1120.png). The horizontal field grew from 61.35° to 74.82°. Projecting the inlay’s 98 vertices through the actual rendering lens gave at least 2.908 px of bottom clearance across desktop tests. The [touch postcard](after-jar-320.png) matched its [earlier copy](before-jar-320.png) byte for byte.
- The 152 closed-journal views matched exactly, including ordinary and expanded layouts, with at least 7.125 px below the inlay. Both builds exercised keyboard crouch, turning and walking away at 1× and 2×, both story returns, direct close and reopening.
- At 1120 × 790 and 320 × 568 in both renderers, the six filters showed 22 walks, 24 landmarks, 11 places still to visit, an empty album, postcards and all 11 places. From the 2× view, save a card, open it, pin it and open the pin. Travel to another landmark, return to the same magnified jar, and open the saved card again. Compare the pinned card after travel on desktop ([before](before-pinned-1120.jpg), [after](after-pinned-1120.jpg)) and touch ([before](before-pinned-320.jpg), [after](after-pinned-320.jpg)). All three downloaded copies in each run matched the original PNG.
- Each build made 28 verified downloads including the copies. Chrome reported no page errors. Touch input was emulated. Live hardware remains untested.

## Touch trial

Both releases have an older 1× issue with the journal open on a short touch view. Thirteen of the 98 projected vertices fall below the lower edge with a maximum crop of 0.795–2.628 px depending on height. This affected both answers on all six WebGL sizes and the two 320 × 568 Canvas checks. The 2× view and closed journal keep the whole ring.

A private browser test extended the existing 55 mm eye adjustment to this open-journal view. Compare the [shipped frame](after-open-1-320.jpg) with the [test frame](trial-open-1-320.jpg). All 14 affected views cleared the edge by 1.054–3.486 px. The 14 corresponding 2× views matched exactly. Closing the journal restored all eight control frames at 320 × 568 across both backends. This change lives only in the [test driver](../../../../qa/seedrise_jar.py). Check compact landscapes, expanded mode, manual movement, saved cards at 1× and orientation changes before adopting it.

## Repeat

From the checkout root, run `python -B game/qa/seedrise_jar.py verify` to recompute the comparisons from the [recorded browser observations](records.json.gz) and check the 12 paired images and the trial photo against [their hashes](tour.json). The archive records `before` and `after` by renderer and width. Each entry contains `closed`, `journal` and, for WebGL, the independent `zoom` run. The separate `trial` entries use the Seedrise server with one client script intercepted only in the test page.

To repeat with Python Playwright, Pillow and Chrome, serve Pinroll and Seedrise separately and substitute the two port numbers below. Use fresh scratch folders. Only `seal` replaces this evidence.

```powershell
python -B game/qa/seedrise_jar.py capture --url http://127.0.0.1:5081 --folder .local-check/sprout-jar-repeat/before
python -B game/qa/seedrise_jar.py capture --url http://127.0.0.1:7288 --folder .local-check/sprout-jar-repeat/after
python -B game/qa/seedrise_jar.py seal --folder .local-check/sprout-jar-repeat
```
