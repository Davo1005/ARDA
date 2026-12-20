# Caprail · around the stair rail

[Armenian comparison viewer](../index.html) · [Photograph readings](comparison.json) · [90 ms replay](../traces/after-90.json.gz) · [Browser checks](viewer.json)

Choose the team, the timing change and the part of the turn. The photographs compare the same simulation instant from the same fixed camera. Drag the slider or play the overhead route to see the runner's position change. The teal button jumps to the closest recorded approach in the new route. The photos stay at the selected step. Each pair of clearance bars shares a scale, which changes as the runner moves.

## Timing changes

* At 90 ms, replace every 71 ms step in the repeating 3, 71, 36, 100, 5, 43, 2 and 56 ms sequence. Both runners used to touch rail 26, then wall 20, then wall 22.
* At 16 or 36 ms, shorten only step 625 for Cyan 4 or 329 for Amber 2. The two picture choices show that step and the 100 ms stride two updates later. Only wall 22 was touched before. Step numbers start at zero.

The fourth column marks a contact in Sailframe, with zero clearance. The new runner can reach the same wall later. The final column checks the entire new route independently of the photograph.

| Runner | Substitute | Block | Photo step | Gap then, mm | Closest gap, mm and step |
|---|---:|---:|---:|---:|---|
| C4 | 90 ms | 26 | 529 | 151.070 | 150.106 at 537 |
| C4 | 90 ms | 20 | 537 | 156.163 | 10.108 at 553 |
| C4 | 90 ms | 22 | 547 | 554.213 | 30.261 at 557 |
| A2 | 90 ms | 26 | 281 | 151.107 | 150.110 at 289 |
| A2 | 90 ms | 20 | 289 | 156.161 | 10.108 at 305 |
| A2 | 90 ms | 22 | 299 | 554.213 | 30.261 at 309 |
| C4 | 16 ms | 22 | 627 | 105.367 | 103.543 at 631 |
| A2 | 16 ms | 22 | 331 | 105.366 | 103.542 at 335 |
| C4 | 36 ms | 22 | 627 | 93.287 | 92.636 at 626 |
| A2 | 36 ms | 22 | 331 | 93.286 | 92.635 at 330 |

The two 90 ms visits finish 335 ms later than in Sailframe. With either one-step change the arrival times match. At the shortened step itself both renderers show identical pixels for each runner. The eight matching pairs share the earlier image. The other 20 pairs all change by the time of the former contact.

The 0.90 m square in the plan is the horizontal collision footprint. The measurements give the larger of its two signed axis gaps to the rectangular block, clamped at zero. They refer to the end of each recorded movement update. The three decimal places in the table describe simulation coordinates. The appearance of clothing and boots does not determine collision clearance.

## Capture and verification

The visitor cameras stand on valid flooring. For each seat and schedule the game receives the recorded position, yaw, motion flag, contact count and post-step time. The normal client tracker supplies the leg pose. A second render without the runner checks that both releases draw identical backgrounds. The zoom uses a common crop of the lossless game images. The photographs are unchanged when the diagram plays.

The offline checks loaded 48 unique images for all 28 pairs, validated 704 paired diagram positions per viewport, and tested zoom, play, pause, the keyboard, the nearest approach and the return to the photo step. Chrome passed at 1200 × 900 and 320 × 568 without horizontal overflow.

Run from the repository root with Python 3.10+, Playwright, Pillow and Chrome. Use the Sailframe and Caprail servers in the first two commands. The capture test reads native tapes in `.local-check/caprail-trace` when available and can also use the committed compressed traces. Use the last three commands to check the archive offline.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/caprail_views.py before --url http://127.0.0.1:5081
python -B game/qa/caprail_views.py after --url http://127.0.0.1:7240
python -B game/qa/caprail_views.py compare
python -B game/qa/caprail_chart.py
python -B game/qa/caprail_views.py verify
python -B game/qa/caprail_chart.py --verify
python -B game/qa/caprail_viewer.py
```
