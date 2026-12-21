# Dyer’s Cut · Gold along the rim

In [Dyer’s Cut](http://127.0.0.1:5081/?world=marrakesh), follow **Find the forgery → Hidden jars → Dyed screens → Water census → Census lens**. Take **Notched** or **Smooth → See original**. Open **Field journal** and switch from 2× to 1×. Look at the gold ring below the feather on the left jar. Rotate the screen, try **Expand view**, then return to the journal.

| View | Amberfold | Goldrim |
| --- | --- | --- |
| 320 × 568 at 1× | [Screen](before-webgl-320-match-1-320.jpg) · [PNG](before-webgl-320-jar.png) | [Screen](after-webgl-320-match-1-320.jpg) · [PNG](after-webgl-320-jar.png) |
| 320 × 568 at 2× | [Screen](before-webgl-320-match-2-320.jpg) · [PNG](before-webgl-320-jar-2.png) | [Screen](after-webgl-320-match-2-320.jpg) · [PNG](after-webgl-320-jar-2.png) |
| 568 × 320 at 1× | [WebGL](before-webgl-320-match-1-568.jpg) · [Canvas](before-canvas-320-match-1-568.jpg) | [WebGL](after-webgl-320-match-1-568.jpg) · [Canvas](after-canvas-320-match-1-568.jpg) |
| 568 × 320 expanded | [WebGL](before-webgl-320-match-1-expanded-wide.jpg) | [WebGL](after-webgl-320-match-1-expanded-wide.jpg) |
| Walks rotated | [WebGL](before-webgl-320-rotate-walks.jpg) | [WebGL](after-webgl-320-rotate-walks.jpg) |
| Desktop | [1×](before-webgl-1120-match-1-1120.jpg) · [2×](before-webgl-1120-match-2-1120.jpg) | [1×](after-webgl-1120-match-1-1120.jpg) · [2×](after-webgl-1120-match-2-1120.jpg) |

## At the jar

All 146 baseline measurements reproduced the [Amberfold observations](../../amberfold/jar/README.md). In the 14 cropped portrait views, 13 of the inlay’s 98 vertices originally fell below the canvas. On both paths Goldrim kept all 98 inside. Projecting through the actual rendering lens gave these minimum margins. Negative numbers mean the tip fell outside the picture.

| Touch portrait at 1× | Pairs | Before | After |
| --- | ---: | ---: | ---: |
| 320 × 568 WebGL and Canvas, 360 × 640 and 375 × 667 WebGL | 8 | −0.795 px | 1.054 px |
| 390 × 844 WebGL | 2 | −2.628 px | 3.486 px |
| 420 × 660 and 421 × 660 WebGL | 4 | −1.064 px | 1.411 px |

The [story records](records.json.gz) cover 70 WebGL touch views, 38 Canvas touch views and 38 WebGL keyboard views with reduced motion. All six filters kept their entry counts. **Walks** stayed selected through rotation and a forward walk of at least one metre. The rendered eye returned to its ordinary height during movement. Both answers, the walk and a direct close restored the original camera.

Each build saved three 1× postcards under **All places**, reopened each download in the journal and also saved three 2× postcards under **Walks**. Every PNG preserved the canvas and carried the **Jar carving** caption. All three 2× files and the desktop 1× file matched byte for byte. The [summary](tour.json) includes SHA-256 digests for 22 photo pairs.

## Landscape and expansion

All 52 clipped inlay readings in the main test now have at least 1.054 px below the tip. This total includes the 14 portrait cases, repeated filter states, rotations and expansions. The 18 cases that needed outer panel scrolling all fit. The standing position stayed fixed. Portrait 2×, portrait with the journal closed and all desktop frames matched. At 568 × 320 the journal now sits beside the picture, so both zooms use a narrower, taller canvas.

| At 568 × 320, 1× | Canvas before → after | Outer scroll before → after | Bottom margin before → after |
| --- | --- | --- | --- |
| Journal open | 502 × 62 → 303 × 137 | 177 → 0 px | −0.795 → 2.330 px |
| Journal closed | 502 × 62 → 554 × 97 | 157 → 0 px | −0.795 → 1.649 px |
| Expanded | 554 × 204 unchanged | 0 → 0 px | −2.615 → 3.469 px |

All measured controls in the ordinary landscape views passed centre hit tests and had at least 44 × 44 CSS pixels. Two older constraints remain. The expanded postcard button is 38 px high at 568 × 320. After a preview and a return to **Walks** in portrait, the filter can sit outside the journal’s internal scroll window. The movement controls remain visible.

The [rotation sweep](rotation.json.gz) adds 84 comparisons with motion enabled. It checks 21 emulated touch viewports at 1× with the journal open or closed, before and during expansion. Turning with the right arrow released the adjustment. **Return to start** restored the initial view. These measurements came from Chrome. The browser emulated touch. No physical phone or safe-area override was used in this suite.

All 64 previously clipped inlays in this sweep now clear the canvas. Both expanded views at 1024 × 768 already fitted. A 13.36 mm eye adjustment increased their margin from 6.945 to 11.451 px. At 1366 × 768 the expanded margin went from −8.357 to 11.087 px. None of the six portrait sizes changed with the journal closed.

The compact layout covers landscape touch screens 470–699 px wide and up to 440 px high. All 20 cases that required scrolling the outer panel in the rotation sweep now fit. At 479 × 320, the smallest landscape size in this sweep, the panel previously scrolled by 132 px with the journal closed and 154 px with it open. The compact **Landmarks** list uses 64 × 39 px thumbnails and a 6 px gap to leave room for longer names.

## Repeat

Use Python 3.10 or later and Pillow for `python -B game/qa/goldrim_story.py verify`. With Playwright and Chrome installed, repeat the two WebGL routes on Goldrim with `python -B game/qa/goldrim_story.py live --url http://127.0.0.1:5081`.

To compare two local publications, run the [story](../../../../qa/goldrim_story.py) and [rotation](../../../../qa/goldrim_story_orient.py) scripts on each build. The first four commands write to `.local-check/goldrim-story`. The last replaces the archive.

```powershell
python -B game/qa/goldrim_story.py before --url http://127.0.0.1:5081
python -B game/qa/goldrim_story_orient.py before --url http://127.0.0.1:5081
python -B game/qa/goldrim_story.py after --url http://127.0.0.1:7296
python -B game/qa/goldrim_story_orient.py after --url http://127.0.0.1:7296
python -B game/qa/goldrim_story.py seal
```
