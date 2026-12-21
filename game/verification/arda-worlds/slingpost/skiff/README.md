# Saffron Tideworks · Deliver case on narrow phones

At 699 × 320, players can now see the case, movement keys and hint together. The original dialog scrolled by 94 px. At 700 × 315 it scrolled by 18 px. Both now fit without scrolling, including a visit from another city with two status messages on screen.

[Recorded measurements](report.json) · [Original browser samples](samples.json.gz) · [Test driver](../../../../qa/slingpost_skiff.py) · [Quillmark findings](../../quillmark/skiff/README.md)

## Try the trip

In Explore, open Saffron Tideworks and choose **Deliver case**. At 1×, tap the case with two white stripes. Choose Shutter, Sail and Signal, tap the second switch, then the bow lamp. To try the fourth footer button, start at Kiln Arcade and travel through Field journal and Landmarks. Back to Kiln Arcade restores the earlier view.

| Screen and state | Quillmark | Slingpost |
| --- | --- | --- |
| 699 × 320, choose a case | [Before](before-699x320.jpg) | [After](after-699x320.jpg) |
| Two messages | [Before](before-699x320-alert.jpg) | [After](after-699x320-alert.jpg) |
| Expanded with postcard warning | [Before](before-699x320-full.jpg) | [After](after-699x320-full.jpg) |
| Return to Kiln Arcade | [Before](before-699x320-return.jpg) | [After](after-699x320-return.jpg) |
| 700 × 315, choose a case | [Before](before-700x315.jpg) | [After](after-700x315.jpg) |
| Two messages | [Before](before-700x315-alert.jpg) | [After](after-700x315-alert.jpg) |
| Expanded with postcard warning | [Before](before-700x315-full.jpg) | [After](after-700x315-full.jpg) |
| Return to Kiln Arcade | [Before](before-700x315-return.jpg) | [After](after-700x315-return.jpg) |
| 700 × 320, 47 px each side | [Before](before-700x320-side47.jpg) | [After](after-700x320-side47.jpg) |
| 700 × 320, 20 px above | [Before](before-700x320-top20.jpg) | [After](after-700x320-top20.jpg) |
| 699 × 315, both inset changes | [Before](before-699x315-combined.jpg) | [After](after-699x315-combined.jpg) |
| 640 × 320 | [Before](before-640x320.jpg) | [After](after-640x320.jpg) |
| 1024 × 768 | [Before](before-1024x768.jpg) | [After](after-1024x768.jpg) |

## What changed

The layout uses the space left after safe-area padding. At 521 CSS px or wider in coarse-pointer landscape mode, this story can keep controls beside the picture when the dialog has at least 420 px inside. The toolbar gives space back to the picture until the toolbar reaches 244 px. The 700 px screen-width and 316 px screen-height cutoffs are gone. Narrow columns use tighter gaps and smaller labels. When the controls need a second row, the picture gets shorter. Expanded view remains available.

The centre choice is measured horizontally through the projected centres. The distance to adjacent centres limits the choice when the circles overlap. The hit diameter limits it when the circles are separate. A 291 × 179 picture provides at least 44 px along this line at 1×. The story, map revision and picking rules stay the same.

| Screen | Side / top insets | Scroll before, plain / two messages | Scroll after | Middle width at 1×, before → after |
| --- | --- | ---: | ---: | ---: |
| 699 × 320 | 44 / 0 | 94 / 149 | 0 | 15.74 → 44 |
| 700 × 315 | 44 / 0 | 18 / 50 | 0 | 15.74 → 44 |
| 700 × 320 | 46 / 0 | 0 / 0 | 0 | 44 → 44 |
| 700 × 320 | 47 / 0 | 9 / 41 | 0 | 15.74 → 44 |
| 700 × 320 | 44 / 19 | 0 / 0 | 0 | 44 → 44 |
| 700 × 320 | 44 / 20 | 14 / 46 | 0 | 15.74 → 44 |
| 699 × 315 | 47 / 20 | 99 / 154 | 0 | 15.74 → 44 |
| 640 × 320 | 44 / 0 | 144 / 199 | 0 | 15.74 → 44 |

All measurements use CSS pixels. Each side uses the indicated inset and the bottom has 21 px. For the 699 × 315 row, the picture with both messages measures 308.42 × 179. On the journal trip at 699 × 320 with both messages, the earlier dialog scrolled by 199 px. The final picture measures 311.59 × 184.44 and the bottom controls clear the edge by 26.83 px.

## Checks and limits

- With both notices visible, a Chrome touchscreen tap 21 px to the right of centre picked the middle case **4/16 before and 16/16 after**. Each renderer ran the eight rows above. Six baseline attempts required scrolling the picture into view. The driver measured that scroll separately, recomputed the centre and tapped it with the same offset. No final attempt required scrolling. The offset is fixed. Human accuracy still needs testing.
- Each build completed 24 story visits across WebGL and software Canvas, 1× and 2×, ordinary and expanded views, with and without insets. The 168 selections per build covered both wrong choices, retries, success and the lamp. All 72 outside taps preserved the stage and slot. Every visit restored the entry pose. At 2× the middle width rose from 31.48 to 62.93 px on the 699 px screen and to 63.04 px on the 700 px screen.
- Both renderers ran 54 layout checks per build. All 46 focus configurations kept control edges and the middle width at least 44 px with zero dialog overflow in the ordinary, two-message and expanded warning views. The two existing status regions received test text. The journal message hides as usual in expanded view. Each renderer also completed the 18-action journal path at both focus sizes. A separate fine-pointer sample, portrait and 520 px control matched their earlier measurements.
- **Use expanded view on tighter screens.** At 638 × 320 and 44 px side insets the middle choice is 43.93 px wide. At 568 × 320 without insets it is 39.69 px. At 521 × 320 with insets it is 26.21 px. All six additional landscape stress cases at 521 px or wider reached 44 px in expanded view. At 520 × 320 the older mobile layout still scrolls by 72 px. Test that breakpoint separately.
- These runs used Chrome touch emulation. No physical phone was available. Real device cutouts, larger system fonts and other mobile browsers remain unverified.

## Repeat

With Python 3.10+ and Pillow, check the measurements, 26 screenshots and hashes from the repository root. This works offline.

```powershell
python -B game/qa/slingpost_skiff.py verify
```

With Chrome, Playwright for Python and a running Slingpost build, use the short cross-city test. It starts at 699 × 320 and switches to 700 × 315 with 47 px sides, 20 px above and 21 px below, then returns to Kiln Arcade.

```powershell
python -B game/qa/slingpost_skiff.py live --url http://127.0.0.1:7281
```

The full comparison used Quillmark on port 5081 and Slingpost on 7281 with the served file hashes in the report. Use the matching builds and a fresh folder to record it again. Completed visits resume. Sealing rewrites this archive.

```powershell
python -B game/qa/slingpost_skiff.py before --url http://127.0.0.1:5081 --folder .local-check/skiff-width
python -B game/qa/slingpost_skiff.py after --url http://127.0.0.1:7281 --folder .local-check/skiff-width
python -B game/qa/slingpost_skiff.py seal --folder .local-check/skiff-width
```
