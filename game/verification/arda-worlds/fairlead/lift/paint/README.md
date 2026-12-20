# Cerulean Lift · Colour comparison at the clinic

Try the **two chalk bands** for the next art pass. The porters' repair paint follows the existing foot and crown rails. Their chalk on the west posts remains distinct from the automated checkpoint's orange locks on the east. This study only overrides the lamp module in isolated browser pages.

At step 338 on narrow WebGL, A1 sees the coloured posts in just one column of pixels in the [first trial](../README.md). Substituting brighter amber (`hlWhip`) for orange brings two pixels to the threshold of 32. Keeping the original posts and painting the existing 36 mm and 32 mm rails in `hlCut` brings six pixels to or above the threshold and raises the peak difference to 63. This is still a subtle detail at that range. Keep it as scenery and leave navigation cues to more visible landmarks.

| Step 338, 360 × 204 | Published | Amber east posts | Chalk bands |
|---|---|---|---|
| A1 looking at C6 | [A1](live-narrow-a1-338.webp) | [2 strong pixels](amber-narrow-a1-338.webp) | [6 strong pixels](bands-narrow-a1-338.webp) |
| C6 looking at A1 | [C6](live-narrow-c6-338.webp) | [486 strong pixels](amber-narrow-c6-338.webp) | [553 strong pixels](bands-narrow-c6-338.webp) |

Strong pixels have an absolute difference of at least 32 in one RGB channel from the published image. The first trial had 0 for A1 and 465 for C6 here. Across all 30 views, the bands produce more strong pixels than the first trial. Amber beats the bands in some distant views, including 206 versus 203 on 800 × 450 WebGL at this same step.

[Results and exact substitutions](results.json) · [Replay evidence](runs.json.gz)

All 30 fresh baseline frames match the original photographs by decoded RGB hash. Each variant preserves every vertex and face index. Amber reassigns 24 faces and the bands reassign 72. All 600 equipped rival masks per variant match the baseline in depth hash and count of colour-visible pixels. The five photographed steps are 329, 334, 338, 340 and 349 from each side on two WebGL sizes and Canvas. The masks cover both assignments in both directions and both motion samples at steps 327–351.

Run `python -B game/qa/fairlead_paint.py verify` offline to check the recordings and recompute the six linked frames' differences. For a fresh capture use `capture --url http://127.0.0.1:5081` on the unchanged lamp with Chrome, Playwright and Pillow. Each trial has its own browser context. The remaining image comparisons use archived difference maps.
