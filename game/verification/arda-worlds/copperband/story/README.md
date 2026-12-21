# Salt Archive · Field radio

Choose **Explore Salt Archive → Find the well → Salt**. The three knobs below the paper crystal now have copper surrounds, brass centres and ivory marks. They point up-left, just right of vertical and up-right. Select 1× to see all three tuning bands and the complete register patch. The regular 2× view crops the upper two bands and part of the patch on both screens. On a narrow portrait display, expand 2× to see all the clues together.

| Input | 2× | 1× | Expanded 2× |
| --- | --- | --- | --- |
| Keyboard, 1120 × 790 | [Earlier](before-salt-1120.jpg) · [Now](after-salt-1120.jpg) | [Earlier](before-wide-1120.jpg) · [Now](after-wide-1120.jpg) | [Earlier](before-expanded-1120.jpg) · [Now](after-expanded-1120.jpg) |
| Emulated touch, 320 × 568 | [Earlier](before-salt-320.jpg) · [Now](after-salt-320.jpg) | [Earlier](before-wide-320.jpg) · [Now](after-wide-320.jpg) | [Earlier](before-expanded-320.jpg) · [Now](after-expanded-320.jpg) |

## Reading the controls

The [driver](../../../../qa/copperband_tour.py) samples the live Explore canvas under reduced motion, before JPEG compression. Each cell counts changed RGB pixels within the projected octagonal caps, left to right. The eight rectangles surrounding the three knobs include a three-pixel margin. No pixels changed outside the caps **within these rectangles**. All 96 crystal-arm probes and the visible register and band samples matched. Measurements cover this side of the radio.

| Width | 2× | Expanded 2× | 1× | Expanded 1× |
| --- | --- | --- | --- | --- |
| 1120 | 3097 / 2950 / 2685 | 3743 / 3562 / 3240 | 790 / 755 / 687 | 953 / 909 / 827 |
| 320 | 188 / 179 / 162 | 355 / 337 / 306 | 52 / 49 / 44 | 94 / 89 / 83 |

The verifier estimates the mark direction from the centroid of changed pale pixels relative to the projected octagon centre, clockwise from up. It accepts blended pixels with R and G at least 100, G at least B, B at least 95 and R within 34 of G. The separate bright count requires RGB at least (150, 135, 105). In a development trial the right-hand mark had no bright pixels at 320 in regular 1×. Increasing line width from 0.17 to 0.24 cap radii gives all three marks at least three bright pixels in each framing. At 320 the standard 1× counts are 3 / 3 / 3 and expanded 2× gives 17 / 19 / 17. Physical phone readability remains untested.

## Explore routes

Per build and input, 42 visits cover all 20 choices of [Find the well](../../../../qa/brinefold_tour_check.py), including wrong turns through Eye, Two and Blue, the [missing record](after-error-320.jpg), retries, backtracking, Again, manual zoom, reduced motion, return, exit and reopening Explore. There are 25 short SoloCamera walking probes. The extra route checks four radio framings and all 18 choices in **Mark well** across 23 observations. The player rejects two dry sites, restores [water](after-water-320.jpg), retries the sealed packets, turns the wheel for [harvest](after-harvest-320.jpg), replays, returns to the map and restores the starting pose.

[The record](tour.json) contains the keyboard and touch rows under `builds.before` and `builds.after`. Measurements are in `matches[].frames`. The 30 screenshot pairs and unpacked RGBA samples each have SHA-256 checks. Use Pillow and Playwright from the repository root. Live mode uses Chrome, writes to scratch and compares per-knob counts with a tolerance of 3% or four pixels, whichever is greater. Omit `--touch` for keyboard.

```sh
python -B game/qa/copperband_tour.py verify
python -B game/qa/copperband_tour.py live .local-check/copperband-story/live-touch --url http://127.0.0.1:7268 --touch
```

To regenerate from Dewlace and Copperband publications, record both then seal the archive.

```sh
python -B game/qa/copperband_tour.py http://127.0.0.1:5081 .local-check/copperband-story/story-before
python -B game/qa/copperband_tour.py http://127.0.0.1:7268 .local-check/copperband-story/story-after
python -B game/qa/copperband_tour.py seal .local-check/copperband-story
```
