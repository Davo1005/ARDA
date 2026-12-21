# Ink Junction · Hand press

Choose **Find the bird**, **South face** and **Left sheet**. The other entrance uses **North face** and **Right sheet**. Continue through **See mark**, **Three**, **On air** and **Hand press**. Mint and red give different clues. Choose gold, then tap the brass handle to print. Leave expanded view to use **Retry** or **Ink**. Compare the [original short screen](before-568-tray-1.jpg) with the [new layout](after-568-tray-1.jpg), [handle](after-568-tray-2-handle.jpg), [rolling press](ink-rolling.jpg) and [downloaded postcard](ink-card.png).

## Measured results

The same 96 taps aimed at the red well selected it **72 times before and 96 times after**. Twenty-four selections previously went to a neighbour. Both builds also accepted all 64 outside-well taps and 32 handle pulls. Each row covers both approaches, both zoom levels and ordinary and expanded views. Pitch is the projected distance between adjacent well centres at 1× in CSS pixels.

| Screen | Ordinary pitch before → after | Expanded pitch before → after | Red results before → after |
| --- | ---: | ---: | ---: |
| 320 × 568 | 38.027 → 44.059 | 40.388 → 44.059 | 16 → 24 |
| 390 × 844 | 47.206 → 47.206 | 49.567 → 49.567 | 24 → 24 |
| 568 × 320 | 13.624 → 44.059 | 43.851 → 45.767 | 16 → 24 |
| 720 × 360 | 19.903 → 45.237 | 52.366 → 52.366 | 16 → 24 |

The press shares the landscape story toolbar with Deliver case. The canvas can extend past the visible frame to preserve the ink spacing. Expand sits on the left to clear the handle. The 568 × 320 tray no longer needs 144 px of panel scrolling. The four primary sizes retain the same camera pose at both zoom levels. The story and moving press scripts have matching hashes. The separate landmark change in `hand-press.js` accounts for different map revisions.

## Coverage and limits

- Chrome touch emulation exercised both entrances, retries, real taps at 0 and ±21 px from red, taps 21 px outwards on the outer wells, and 21 px right of the handle. Eight returns per build restored the original pose. At each final target the centre and ±21 px on each axis reached the canvas. The verifier also checks 22 px of clearance to the visible frame and the actual recipient of each well tap.
- The main comparison uses reduced motion. A separate 568 × 320 run exercised labelled colours, sampled the print stroke, compared the downloaded PNG with the retained camera image, checked the Sunbird print caption, and verified walking clearance and return. The postcard includes the rendered canvas, which can show more scenery than the cropped viewport.
- Sixteen extra Canvas fallback taps checked rotation, both zooms, both display modes, 44 px side insets at 568 and 720, and 47 px sides with a 20 px top inset at 512. All selected mint. Very narrow frames constrain the magnified image to keep the outer wells and handle reachable together. At 512 × 320 with those cutouts the ordinary pitch goes from 44.059 to 74.522 px when zoomed. No physical handset was available.

## Replay

Run `python -B game/qa/presswell_ink.py verify` with Python and Pillow. It rebuilds [the report](report.json) from [the captured samples](samples.json.gz), checks the projection, and verifies the 24 photo pairs, motion captures and card. The following Playwright and Chrome commands reproduce the browser runs with Giltbarb and Presswell hosted separately. Use fresh scratch storage. Sealing replaces the archived files.

```powershell
python -B game/qa/presswell_ink.py before --url http://127.0.0.1:5081
python -B game/qa/presswell_ink.py after --url http://127.0.0.1:7284
python -B game/qa/presswell_ink.py seal
python -B game/qa/presswell_ink.py live --url http://127.0.0.1:7284
```
