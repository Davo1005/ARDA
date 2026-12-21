# Saffron Tideworks · choosing the middle case

A private layout study on Plimsoll. The shipped game uses the original toolbar. The [browser driver](../../../../qa/shutter_skiff.py) adds styles to the current Explore dialog in Chrome. The world, camera bearings, zoom factors, target coordinates, hit test, story logic and source files stay unchanged.

**Try the side column next for Deliver case.** On the smallest full run the middle case accepts a 44 px horizontal span at 1×, up from 22.5 px. The shorter toolbar reaches 26.93 px. The side column keeps the clue and labeled choices on the left, with movement and turn keys below the picture. At 2× the picture crops the outer posts of the stand. The three cases and the switches remain in view. The player can still expand the picture.

| 740 × 360 with 44 px side and 21 px bottom insets | Original | Shorter toolbar | Side column |
| --- | --- | --- | --- |
| Choose a case | [View](before-740-cargo-1.jpg) | [View](compact-740-cargo-1.jpg) | [View](side-740-cargo-1.jpg) |
| Choose a signal | [View](before-740-signal-1.jpg) | [View](compact-740-signal-1.jpg) | [View](side-740-signal-1.jpg) |
| Tap the bow lamp | [View](before-740-answer-1.jpg) | [View](compact-740-answer-1.jpg) | [View](side-740-answer-1.jpg) |
| Tap 18 px right of the middle case | [Wrong case](before-offset.jpg) | [Wrong case](compact-offset.jpg) | [Loaded](side-offset.jpg) |
| Cases at 2× | [View](before-740-cargo-2.jpg) | — | [View](side-740-cargo-2.jpg) |

## Where the choice changes

At the target centreline, the middle choice spans the smaller of the hit diameter and the distance between adjacent projected centres. Where circles overlap, the nearest centre wins. Merely enlarging all three circles would leave that boundary in place. Dimensions below are CSS pixels with insets, standard view and the clue open. Both renderers agreed.

| Screen | Original frame | Side frame | 1× original | 1× shorter | 1× side | 2× original | 2× side |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 740 × 360 | 644 × 91.5 | 333.33 × 249.75 | 22.50 | 26.93 | 44 | 44 | 67.32 |
| 844 × 390 | [748 × 121.5](before-844-cargo-1.jpg) | [420 × 279.75](side-844-cargo-1.jpg) | 29.88 | 34.30 | 44 | 44 | 84.83 |
| 915 × 412 | [819 × 143.5](before-915-cargo-1.jpg) | [491 × 301.75](side-915-cargo-1.jpg) | 35.29 | 39.71 | 49.47 | 47.05 | 98.93 |

Emulated Chrome touchscreen taps 18 px right of the middle case and 18 px left of the middle signal selected the intended item **0/12** times in the original, **4/12** with the shorter toolbar and **12/12** with the side column. Each group covers the three screen sizes and two renderers at 1×. Retry and labeled choices recovered every wrong selection. These counts describe fixed offsets. Human accuracy still needs testing.

Separately, 84 complete story visits exercised 588 selections and 252 outside taps in WebGL and software Canvas. For cases and switches the driver tapped 2 px inside the expected horizontal limit towards another choice, then tapped the lamp at its centre. It also tapped 3 px past the left edge of each group's first circle. All selections matched and every outside tap preserved the stage and slot. Tests reached both wrong cases and signals, each retry, Shutter, Sail, Signal and home. Return to start restored the original position, heading, stance and zoom.

The original and side layouts each have 36 visits, covering 1× and 2× with and without insets, plus expanded view with insets. The shorter toolbar has 12 inset visits at both zooms. Across 1,260 snapshots, control centres were reachable, button and select edges measured at least 44 px and the dialog stayed within its bounds. The driver checks clue and hint overflow, title clearance at picks, matching controls and text, and identical expanded-view samples. It does not exercise every movement or save action.

The offline check independently projects the centres and radii from the original relative coordinates and verifies that the discs fit in every tested frame. At 1× adjacent centre spacing is `0.48 × min(0.77 × width, 1.25 × height) / 2.44`. To keep it at least 44 px, reserve a canvas of at least **291 × 179 CSS pixels** after messages, insets and hints. This is a geometric minimum. Button reach and text wrapping need their own checks.

## Checks needed before integration

- **Keep the return action inside the safe area.** Opening Saffron from Kiln Arcade's journal adds a button. Bottom clearance falls from [45.50 px](before-return.jpg) to [17.70 px](side-return.jpg), below the 21 px inset. A [four-button footer](fit-return.jpg) restores 42.20 px. With that footer, 18 labeled story actions, opening and closing the journal, and Back to Kiln Arcade all worked. Test longer return labels, translated text and larger type before shipping.
- **Start conservatively.** Limit a first implementation to active Skiff visits with a coarse pointer in landscape at least 740 × 360 and up to 440 px high. Keep the original layout for other activities, expanded view and smaller screens. Use the conditional footer only in that scope. Clear the layout when leaving the story. Check keyboard focus order against the moved zoom control.
- **Allow room for status messages.** A separate WebGL check measured 12 landscape sizes and one portrait size with two injected status messages, one at a time. At 700 × 320 a two-line journal notice reduced the middle width to 43.586 px. Dismissing the clue at 740 × 360 left controls reachable. These were layout probes only. Test physical phones, simultaneous messages, rotation and cross-world transitions separately.

## Reproduce

The [report](report.json) contains counts, dimensions, revision and hashes. The [samples](samples.json.gz) contain the original measurements and action results. From the repository root with Python and Pillow, check them and the 21 JPEGs offline.

```powershell
python -B game/qa/shutter_skiff.py verify
```

For a fresh capture use Chrome, Playwright for Python and a running Plimsoll build. Choose an unused scratch folder because the driver resumes existing visits. Capture rewrites this evidence directory. The seal command rebuilds it from completed scratch data without launching Chrome.

```powershell
python -B game/qa/shutter_skiff.py capture --url http://127.0.0.1:5081 --folder .local-check/shutter-skiff/replay
python -B game/qa/shutter_skiff.py seal --folder .local-check/shutter-skiff/replay
```
