# Saffron Tideworks · Landscape delivery

A 32-action path follows both marks, tries the wrong crate and lamp, makes a delivery and returns to the original camera. Each step uses the visible touch control. Measurements below use the full outer dialog immediately after the action. A missed centre means the button centre was outside the visible area or covered before any more scrolling.

| Screen | Outer overflow | Minimum frame height in CSS px | Missed centres |
|---|---:|---:|---:|
| 740 × 360 | 32 → 0 | 64 → 93.5 | 70 → 0 |
| 844 × 390 | 1 → 0 | 64 → 123.5 | 0 → 0 |
| 915 × 412 | 0 → 0 | 93.59 → 145.5 | 0 → 0 |

All 96 pairs preserved the labels, visible controls and camera poses. Minimum target edges rose from 38 to 44 px. All final clues fit. Chrome simulated touch with reduced motion. Physical phone performance remains unmeasured.

[Before loading](before-740-12.jpg) · [After loading](after-740-12.jpg) · [Signal before](before-740-27.jpg) · [Signal after](after-740-27.jpg) · [Results](report.json)

Run `python -B game/qa/ripcord_passage.py verify` for the archived evidence. To record in Chrome with Playwright, use the [script](../../../../qa/ripcord_passage.py) with the URL and a fresh scratch path ending in `before` or `after`. The optional `seal` command takes the parent scratch folder and replaces the archive.
