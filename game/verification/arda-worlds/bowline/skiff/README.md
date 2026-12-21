# Saffron Tideworks · Deliver case

The middle case and the middle signal are easier to select on a short landscape touchscreen. On a 740 × 360 screen with insets, moving the controls beside the skiff enlarged each middle choice from **22.5 to 44 CSS px** along its horizontal centreline at 1×. In Chrome, 12 taps deliberately offset by 18 px selected a neighbour on Shutter. All 12 selected the intended item on Bowline.

[Play the same checks](../../../../qa/bowline_skiff.py) · [Measurements and hashes](report.json) · [Recorded actions](samples.json.gz) · [Earlier layout trials](../../shutter/skiff/README.md)

## What the player sees

In Explore, choose Saffron Tideworks and **Deliver case**. Switch off the 2× magnifier to try the wide view. Tap the case with two white stripes, choose Shutter, Sail and Signal, then tap the second switch and the bow lamp. The labeled choices work throughout. Return to start restores the original view.

| View at 740 × 360 | Shutter | Bowline |
| --- | --- | --- |
| Choose a case, 1× | [Before](before-740-cargo-1.jpg) | [After](after-740-cargo-1.jpg) |
| Tap 18 px right of the middle case | [Wrong case](before-offset.jpg) | [Loaded](after-offset.jpg) |
| Signal | [Before](before-740-signal-1.jpg) | [After](after-740-signal-1.jpg) |
| Bow lamp | [Before](before-740-answer-1.jpg) | [After](after-740-answer-1.jpg) |
| Choose a case, 2× | [Before](before-740-cargo-2.jpg) | [After](after-740-cargo-2.jpg) |
| Return to Kiln Arcade | [Before](before-return.jpg) | [After](after-return.jpg) |
| Two status messages | [Before](before-alerts.jpg) | [After](after-alerts.jpg) |
| Clue dismissed | [Before](before-dismissed.jpg) | [After](after-dismissed.jpg) |
| Full-width fallback with 47 px side insets | [Before](before-fallback.jpg) | [After](after-fallback.jpg) |

The column applies to this story on coarse-pointer landscape screens at least 740 px wide and 360–440 px high. The dialog must have 640 × 312 px inside the safe-area padding. A story flag clears on return and close. Expanded view, walking instructions and the open journal keep their own layouts. The column follows the toolbar's button order, with zoom beside Salt walk. A fourth footer slot appears after travel through the journal. At 2× the edges of the stand are cropped. All three choices remain visible.

## Measured boundary

The game uses the nearest centre inside a hit circle. Along the line through the case centres, the middle choice spans the smaller of the hit diameter and the distance between neighbours. Spacing at 1× is `0.48 × min(0.77 × width, 1.25 × height) / 2.44`. This requires a canvas of at least 291 × 179 px for 44 px spacing. The camera, story coordinates and picking rules stay the same. These widths describe a centreline, not a rectangular touch area.

| Screen | Canvas before | Canvas after | 1× before | 1× after | 2× before | 2× after |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 740 × 360 | 644 × 91.5 | 333.33 × 249.75 | 22.50 | 44 | 44 | 67.32 |
| 844 × 390 | [748 × 121.5](before-844-cargo-1.jpg) | [420 × 279.75](after-844-cargo-1.jpg) | 29.88 | 44 | 44 | 84.83 |
| 915 × 412 | [819 × 143.5](before-915-cargo-1.jpg) | [491 × 301.75](after-915-cargo-1.jpg) | 35.29 | 49.47 | 47.05 | 98.93 |

The table uses CSS pixels, 44 px at each side, 21 px at the bottom and the clue open. On the 740 px screen the column stayed active with 46 px side insets and reverted to the original stack at 47 px. A 29 px top inset with 44 px sides also triggered the stack. Across seven fallback configurations the recorded layouts matched, including portrait and the sizes just outside the viewport limits.

## Checks and limits

- The paired run compared Shutter on port 5081 with Bowline on port 7277. The latter preceded a separate Spindle Quay camera adjustment. The report records the served file hashes and the unchanged Saffron map revision. No stylesheet override was used.
- Each build completed 36 visits with WebGL and forced software Canvas across the three sizes. Each size covered 1× and 2× with and without insets, plus expanded view with insets. The 252 selections per build exercised wrong choices, retries and success. Case and signal taps landed 2 px inside the expected boundary. All 108 taps 3 px outside the first circle kept the stage and slot. Each visit restored the entry pose. Expanded samples matched across releases, as did a separate fine-pointer desktop check.
- Each build also received 12 fixed-offset attempts at 1×, 18 px right of the middle case and 18 px left of the middle signal. These are controlled offsets. Human accuracy and physical phones remain unmeasured.
- A separate visit from Kiln Arcade used 18 labeled commands in each renderer, reopened the journal and returned to the original city and pose. Bottom clearance for the controls measured 42.20 px on Bowline against a 21 px inset. The live check taps both middle items and the lamp, then verifies the city return and removal of the story flag.
- Two simultaneous status messages were injected into the existing status regions to exercise layout. At 740 × 360 with 44 px side insets, the picture retained 333.33 × 201 px, and the previous 5 px vertical overflow disappeared. A further 18 px offset tap worked while both messages were present. Chrome touch holds exercised left and right turning, facing north, running forward and crouching backward. The pose stayed still after each release.
- **Remaining limits** include two unchanged sizes outside the new layout. At 700 × 320 the original stack scrolls vertically by 13 px. At 915 × 441 its smallest control edge measures 38 px and the horizontal clearance is 33.72 px with 44 px insets. Check the upper height cutoff and the narrow stack separately. Larger system text and other mobile browsers also need device checks.

## Reproduce

From the repository root with Python 3.10+ and Pillow, verify the recorded actions, derived report and 22 JPEGs offline.

```powershell
python -B game/qa/bowline_skiff.py verify
```

With Chrome, Playwright for Python and the two matching running builds, use a fresh scratch directory. The driver resumes completed visits. Sealing rewrites this archive.

```powershell
python -B game/qa/bowline_skiff.py before --url http://127.0.0.1:5081 --folder .local-check/bowline-replay
python -B game/qa/bowline_skiff.py after --url http://127.0.0.1:7277 --folder .local-check/bowline-replay
python -B game/qa/bowline_skiff.py seal --folder .local-check/bowline-replay
```

For the short cross-city check on a running Bowline build, set its URL. This writes only to scratch.

```powershell
python -B game/qa/bowline_skiff.py live --url http://127.0.0.1:7277
```
