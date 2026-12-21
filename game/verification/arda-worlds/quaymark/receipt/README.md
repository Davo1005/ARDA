# Coil Market · Three umbrella stamps

Choose [Carry mail](http://127.0.0.1:5081/?world=tokyo) and follow **07 → Down → Left → Wings → Post**. The makers send back [three red stamps](sent-320.jpg). Choose [Kites](kite-320.jpg) to visit the wrong stall, then **Receipt** to [read the clue](check-320.jpg) and **Umbrellas** to [deliver the letter](delivered-320.jpg). At 1× on a small screen the curved ends of the handles can dwindle to a single pixel each.

The [public tours](results.json) matched the 86 recorded visits in [Quilltip](../../quilltip/story/tour.json), including replay, retry, both exits, motion and reduced motion. Chrome used keyboard at 1120 × 790 and emulated touch at 320 × 568. The browser trial changed no game or atlas file.

## A wider bend

| View | Installed | Browser trial |
| --- | --- | --- |
| Post, 1× | [Original](installed-1.webp) | [Wider hooks](test-1.webp) |
| Post, 2× | [Original](installed-2.webp) | [Wider hooks](test-2.webp) |

The [test](../../../../qa/quaymark_receipt.py) replayed the public cameras and canvas sizes with the receipt fully extended. It omitted each bend individually while keeping the straight stem. The counts run left to right. Each pixel changed by at least 32 levels in grayscale. Repeated intact renders matched exactly.

| Camera | WebGL 1× | Canvas 1× | WebGL 2× | Canvas 2× |
| --- | --- | --- | --- | --- |
| Post, 288 × 149 | 3,5,5 → 12,12,12 | 3,3,2 → 4,4,5 | 12,15,14 → 32,32,33 | 6,5,8 → 23,23,23 |
| Receipt, 288 × 136 | 5,4,5 → 9,10,9 | 1,1,1 → 5,5,5 | 12,12,12 → 28,28,28 | 5,5,5 → 18,18,18 |

All 48 measurements improved across both screen sizes. The [masks](masks.json.gz) reveal a remaining weakness. In the smaller 1× Canvas **Receipt** view, each trial bend joins diagonally at one corner. The other 45 trial samples stay connected through pixel edges.

## Next step

For **COIL-HOOKS**, try keeping the thicker stem and broad bend, then adjust the lower corner until it stays connected at 1×. Check the animated paper feed, number 07, canopy tips, gold stripe, perforations and separation from the neighbouring stamps. Retain the current camera and both stalls. Repeat with Canvas, WebGL and a physical phone when available.

Run `python -B game/qa/quaymark_receipt.py verify` with Pillow to check the archive. With Playwright and Chrome installed, run `python -B game/qa/quaymark_receipt.py capture --url http://127.0.0.1:5081` against Quaymark. Only `seal` copies fresh evidence from `.local-check/quaymark-receipt` into this folder.
