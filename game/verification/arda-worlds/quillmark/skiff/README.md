# Saffron Tideworks · Deliver case in landscape

At 700 × 320 the player can read the clue, pick the middle case and use the movement controls without scrolling. At 915 × 441 the skiff stays beside the toolbar. Previously, adding one pixel to a 440 px viewport moved the controls above the skiff, reduced the smallest button edge to 38 px and took part of the toolbar into the side inset.

[Measurements](report.json) · [Recorded actions and screen geometry](samples.json.gz) · [Browser driver](../../../../qa/quillmark_skiff.py) · [Bowline findings](../../bowline/skiff/README.md)

## Try it

From Explore, open Saffron Tideworks and choose **Deliver case**. Switch off 2×. Tap the case with two white stripes, choose Shutter, Sail and Signal, then tap the second switch and the bow lamp. Try the same visit from Kiln Arcade through Field journal and Landmarks. The extra return action shares the footer with Save postcard, Field journal and Exit exploration.

| Screen or action | Bowline | Quillmark |
| --- | --- | --- |
| 700 × 320 | [Before](before-700x320.jpg) | [After](after-700x320.jpg) |
| Two notices | [Before](before-700x320-alert.jpg) | [After](after-700x320-alert.jpg) |
| Expanded with postcard notice | [Before](before-700x320-full.jpg) | [After](after-700x320-full.jpg) |
| Visit from Kiln Arcade | [Before](before-700x320-return.jpg) | [After](after-700x320-return.jpg) |
| 915 × 440 | [Before](before-915x440.jpg) | [After](after-915x440.jpg) |
| 915 × 441 | [Before](before-915x441.jpg) | [After](after-915x441.jpg) |
| 915 × 441, story entry | [Before](before-915-cargo-1.jpg) | [After](after-915-cargo-1.jpg) |
| Two notices | [Before](before-915x441-alert.jpg) | [After](after-915x441-alert.jpg) |
| Expanded with postcard notice | [Before](before-915x441-full.jpg) | [After](after-915x441-full.jpg) |
| Visit from Kiln Arcade | [Before](before-915x441-return.jpg) | [After](after-915x441-return.jpg) |
| 1024 × 768 | [Before](before-1024x768.jpg) | [After](after-1024x768.jpg) |

## What changed

For this story only, the side column now starts at 700 × 316 on coarse-pointer landscape screens. The dialog needs 600 × 278 CSS px inside its safe-area padding. The upper height cutoff is gone. A shorter column uses tighter gaps and reserves three lines for notices. In expanded view on screens up to 340 px high the postcard notice shares a row with zoom and save. The hit test, story, camera coordinates and map revision are unchanged.

The numbers below use 44 px side insets, 21 px at the bottom and 1×. The middle choice spans the smaller of the circle diameter and the distance between adjacent projected centres along the centreline. At the edges of the circle the available width is smaller.

| Screen | Picture before | Picture after | Middle case before | Middle case after |
| --- | --- | --- | ---: | ---: |
| 700 × 320 | 604 × 64 | 312.13 × 223 | 15.74 | 44 |
| 915 × 440 | 491 × 329.75 | 491 × 329.75 | 49.58 | 49.58 |
| 915 × 441 | 847.56 × 135.27 | 491 × 330.75 | 33.26 | 49.58 |
| 1024 × 768 | 953.28 × 458.98 | 600 × 657.75 | 75.24 | 60.59 |
| 1366 × 900 | 1285.03 × 615.53 | 942 × 773.75 | 100.91 | 95.13 |

- At 700 × 320 the 13 px of vertical overflow dropped to zero. With a journal return and both messages, overflow fell from 45 px to zero. The picture retained 183.44 px of height and the bottom controls cleared the screen edge by 27.33 px.
- At 915 × 441 the second signal grew from 30.15 to 49.58 px. The shortest button edge grew from 38 to 44 px. Side clearance increased from 33.72 to 48 px.
- On both tablet sizes the controls gained room at the edges. The narrower picture reduces the middle choice's width. It still exceeds 60 px on both tablets at 1×. Expand restores a wider view.

## Why the expanded view got a second pass

At 700 × 320 we added a 19 px top inset to the same side and bottom insets, expanded the view and inserted the two status messages. The journal message normally disappears in expanded view. With the postcard message left above the picture, a tap 21 px right of the middle case selected its neighbour.

| Expanded view | Picture height | Middle width | Selected |
| --- | ---: | ---: | --- |
| [Bowline](before-full-notice.jpg) | 150.50 | 37.01 | Right |
| [First build](interim-full-notice.jpg) | 170.75 | 41.99 | Right |
| [Private CSS trial](trial-full-notice.jpg) | 187 | 44 | Middle |
| [Final build](after-full-notice.jpg) | 187 | 44 | Middle |

Across heights 316, 320, 321, 340 and 341 in WebGL and software Canvas, the same offset selected the middle case 2/10 times on Bowline, 6/10 on the first build and 10/10 on the trial and final build. At the new 340 to 341 threshold, the expanded picture changes from 207 to 191.75 px high with the warning. Both preserve 44 px. These counts apply to the chosen offsets. Human accuracy still needs testing.

## Coverage and remaining limits

Each paired build completed 24 touchscreen visits, 12 per renderer. These covered both focus sizes at 1× and 2×, with and without insets, plus expanded view with insets. The 168 selections per build covered wrong cases and signals, retry, success and the bow lamp. All 72 taps outside the circles preserved the stage and slot. Separate 18-action journal runs returned to Kiln Arcade in both engines and at both sizes. A short live check switched sizes mid-story and selected the middle case and signal with 18 px offsets.

For each renderer, 26 of 31 size and inset combinations qualified for the column. All 26 kept at least 44 px along the centreline and control edges, with no dialog overflow in ordinary view, with both notices, and expanded with the postcard notice. Status text was inserted into the existing live regions for layout testing. No error was forced in storage. A separate fine-pointer sample and the portrait layout matched the baseline. The tests used Chrome touch emulation. A physical phone and larger system fonts remain untested.

**The fallback still needs work.** At 699 × 320 the original toolbar scrolls by 94 px. At 700 × 315 it scrolls by 18 px. At 700 × 320, increasing each side inset from 46 to 47 px leaves only 598 px inside the dialog and 9 px of overflow. A top inset of 20 px instead of 19 also triggers fallback with 14 px of overflow. Check these limits before extending the column further.

## Repeat

From the repository root with Python 3.10+ and Pillow, verify the archive, derived measurements and 26 image hashes offline.

```powershell
python -B game/qa/quillmark_skiff.py verify
```

With Chrome, Playwright for Python and a running Quillmark build, run the cross-city interaction check. Set the URL to the running build.

```powershell
python -B game/qa/quillmark_skiff.py live --url http://127.0.0.1:7280
```

To recapture the historical comparison, use the matching Bowline, interim and final builds identified in the report. Only the trial injects layout rules. Use a fresh scratch folder because completed visits can resume. Sealing rewrites this archive.

```powershell
python -B game/qa/quillmark_skiff.py before --url http://127.0.0.1:5081 --folder .local-check/skiff-replay
python -B game/qa/quillmark_skiff.py interim --url http://127.0.0.1:7279 --folder .local-check/skiff-replay
python -B game/qa/quillmark_skiff.py after --url http://127.0.0.1:7280 --folder .local-check/skiff-replay
python -B game/qa/quillmark_skiff.py seal --folder .local-check/skiff-replay
```
