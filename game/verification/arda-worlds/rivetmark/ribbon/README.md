# Cinder Library · the binders’ ribbon

A little gold ribbon identifies the one book missing from the relay’s count. The [browser experiment](../../../../qa/rivetmark_ribbon.py) adds a wine-coloured fold, nine light stitches and one bright edge to the ribbon on both sides of the field case. The artwork stays inside the existing bookmark. No files in the game or atlas changed for this trial.

| Field case | Existing | Sewn edge |
| --- | --- | --- |
| Looking at the page | [Gold ribbon](before-case-webgl-2.webp) | [Fold and stitches](trial-case-webgl-2.webp) |
| Back of the case | [Reverse](before-back-webgl-1.webp) | [Reverse fold](trial-back-webgl-1.webp) |
| Binders’ stamp at 360 × 204 | [Gold](before-stamp-narrow-1.webp) | [1× detail](trial-stamp-narrow-1.webp) |
| Original 2× bearing | [Radio](before-stamp-canvas-2.webp) | [No visible change](trial-stamp-canvas-2.webp) |
| Face the case | [Original](before-centre-webgl-2.webp) | [No step back](trial-centre-webgl-2.webp) |
| Move 59 cm back | [Original](before-step-webgl-2.webp) | [Wider margin](trial-step-webgl-2.webp) |

## A framing problem at 2×

The atlas bearing is 0.1894 radians. At 1× the ribbon is at the left side of the view. At 2× that same bearing crops the book away entirely in all three render settings, so testing the cue with a close camera alone would miss the problem. Turning to −0.012 radians at the original position brings the forked end, three knobs and schedule bars together. Stepping back an additional 59 cm also works but makes the seam smaller.

The [36 comparisons](trial.json) cover six poses, 1× and 2× and three render settings. Of the 36, the six relay controls and three magnified atlas views stayed identical. The other 27 showed the seam. Four of the six cameras are study positions. These are fixed offline comparisons of game renderings from a browser override. The ordinary UI, movement, story bearing and saved pictures remain unchanged.

## Next check

Test the original position first, offer the revised bearing only as a close-up and give control back immediately after a manual turn. Keep the atlas bearings and the radio’s uneven marks. Compare the first step, standing, crouching, keyboard, touch, both surfaces, occlusion and frame cost before considering a release.

Run `python -B game/qa/rivetmark_ribbon.py verify` with Pillow. To repeat with Chrome and Playwright, `python -B game/qa/rivetmark_ribbon.py capture --url http://127.0.0.1:5081` replaces the six pairs and metrics here. The script overrides only its own trial page.
