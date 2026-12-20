# Nightpost · A sharper point on the courier’s letter

Nightpost keeps the V visible in **214 of 214** gate and walk samples. On the neighbouring turns it improves from **88 to 91 of 102**. All three gains occur at step 475. Every previously successful reading still passes. The two arms remain individually detectable in all 316 readings on each build.

## Where the point changes

Open a paired photograph and magnify the envelope in the courier’s hand near screen pixel (179, 122). The larger winged emblem on the right is a separate mark. The photographs are full 360 × 204 WebGL frames. The measurements compare only the envelope seal because other buildings also changed. Screen rows count down from zero.

| Step and offset | Smoothing | Quilltip | Nightpost | What changes |
| --- | --- | --- | --- | --- |
| 475, +2 | Off | [Flat](before-475-0-2.webp) | [V](after-475-0-2.webp) | The middle column at x 179 reaches row 124, one row lower. |
| 475, +5 | On | [Flat](before-475-1-5.webp) | [V](after-475-1-5.webp) | The top of column 179 moves from row 120 to row 121. |
| 475, +7 | On | [Flat](before-475-1-7.webp) | [V](after-475-1-7.webp) | The same change deepens the notch. |
| 475, centre | On | [V](before-475-1-0.webp) | [V](after-475-1-0.webp) | Both show ten strong pixels in three columns. |
| 474, +4 | On | [Flat](before-474-1-4.webp) | [Flat](after-474-1-4.webp) | The count rises from ten to eleven. Columns 178 and 179 still span rows 120–123 together. |

At 474, +4 the mark also stays flat with smoothing off. Eleven nearby turns still fail the shape test, nine at 474 and two at 475. Each failure still shows a distinct contribution from both arms.

| Market walk step | Smoothing off, out of 17 | Smoothing on, out of 17 |
| --- | --- | --- |
| 474 | 15 → 15 | 10 → 10 |
| 475 | 16 → 17 | 13 → 15 |
| 476 | 17 → 17 | 17 → 17 |

## Measurement

The [driver](../../../../qa/nightpost_point.py) uses Quilltip’s gate and walk poses, standing height and one-times view. Each smoothing setting covers 17 gate bearings, 45 outgoing steps and 45 return steps. The nearby sweep adjusts yaw by `atan(n / (16 × 255))` radians for n from −8 through +8. Its six zero-offset poses overlap the walk. The verifier checks those exact crops twice and reports the two groups separately.

For each of the 316 readings per build, Chrome captures the delivered mark, plain gold and each arm separately. Only the diagnostic tabs substitute the arm list in memory. The 2,528 captures use the published arena, matching poses and the same render time. A strong pixel differs from plain gold by at least 32 in one colour channel. Removing each arm must reveal a contribution unique to it. For the V to pass, a column between the arms must start and end lower than both outside columns. This measures projection in Chrome. Physical phone readability remains untested.

## Verify

From the repository root, with Python, Pillow and Playwright installed, the following command reads the archive offline without opening a browser.

```
python -B game/qa/nightpost_point.py verify
```

For a fresh recording, serve the published Quilltip and Nightpost directories separately and use Chrome.

```
python -B game/qa/nightpost_point.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7261
```

All 1,264 new Quilltip tiles matched the earlier [fixed](../../quilltip/cut/tiles.json.gz) and [turn](../../quilltip/tip/offsets.json.gz) recordings byte for byte. The [compact evidence](marks.json.gz) references those files by digest. Each Nightpost entry stores the bounding rectangle of both arms with one pixel of padding, followed by four packed RGB crops in the order whole, blank, negative and positive. The [comparison](comparison.json) records the map and module hashes, both groups, independent arm counts, turn counts and photographs. Modes 0 and 1 select smoothing off and on.
