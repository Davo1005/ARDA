# Rime Ferry · The covered notches

At the [Bow crane](http://127.0.0.1:5081/?world=stockholm), the crew need to match a sunflower tray to one white notch and spruces to two. Choose **Load ferry → Read seals → Find call → Trace call → Find lever → Check ferry → Use crane**. Lift either tray and look directly behind its wooden edge. The tray covers the marks on the matching frame. The other frame stays readable. The clue and badge still give the counts.

| Public view | Empty frames | Sunflowers | Spruces |
| --- | --- | --- | --- |
| 320 × 568, touch emulation | [Both](320-first.jpg) | [Left](320-sunPick.jpg) | [Right](320-firPick.jpg) |
| 1120 × 790, keyboard | [Both](1120-first.jpg) | [Left](1120-sunPick.jpg) | [Right](1120-firPick.jpg) |

The [two tours](study.json) used Chrome with reduced motion. Each visited 22 stops, tried both orders and deliberately chose an incorrect frame and an occupied frame in each order. The crane held the cargo for retry, protected the first tray and allowed both deliveries. **Return to start** restored the opening view.

## Counting the marks

The [test](../../../../qa/seedrise_ferry.py) replayed the recorded cameras, cargo and canvas dimensions. Each number below counts pixels whose grayscale value changed by at least 32 levels when the relevant white marks were omitted in an isolated tab. Pairs give left and right counts. The first column of counts measures the empty frames. The next two columns count only the **frame** marks with cargo present. The tray column counts the marks on the **lifted tray** for sunflowers and spruces respectively.

| Replay | Empty | Sunflowers | Spruces | Tray marks | Outer tags in trial |
| --- | ---: | ---: | ---: | ---: | ---: |
| 288 × 141 WebGL 1× | 1 / 2 | 0 / 2 | 1 / 0 | 0 / 2 | 7 / 11 |
| 288 × 141 WebGL 2× | 5 / 10 | 0 / 10 | 5 / 0 | 3 / 8 | 21 / 43 |
| 288 × 141 Canvas 1× | 1 / 2 | 0 / 2 | 1 / 0 | 2 / 2 | 3 / 9 |
| 288 × 141 Canvas 2× | 3 / 6 | 0 / 6 | 3 / 0 | 1 / 2 | 15 / 30 |
| 1044 × 552 WebGL 2× | 66 / 132 | 0 / 132 | 66 / 0 | 41 / 70 | 252 / 504 |

The held side lost all qualifying frame pixels in 16 of 16 loaded views across both renderers, zooms and sizes. At 1× in the smallest WebGL view even the lifted sunflower tray's mark missed the threshold. The [raw masks](masks.json.gz) include all nonzero grayscale changes. Duplicate intact renders matched exactly.

## Next test

Compare the [installed view](original-spruces.webp) and [private trial](trial-spruces.webp). Two dark tags put the marks 0.95 m outboard of the frame centres at the same height. All 24 test views retained the same counts with and without cargo for each camera. The two spruce bars had at least one clear column between them. The trial uses browser overrides only. Give the tags a physical mount, check the three amber lamps, tray swing, occupied retries, deck approach and atlas, then repeat with motion enabled. Physical touch devices remain untested.

Run `python -B game/qa/seedrise_ferry.py verify` with Pillow to verify the archive. To repeat with Playwright and Chrome, run `python -B game/qa/seedrise_ferry.py capture --url http://127.0.0.1:5081` against Seedrise. The separate `seal` action replaces this archive from `.local-check/seedrise-ferry`.
