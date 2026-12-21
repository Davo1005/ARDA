# Dyer’s Cut · A journal beside the jar

On a short touch screen, open [Dyer’s Cut](http://127.0.0.1:5081/?world=marrakesh). Follow **Find the forgery → Hidden jars → Dyed screens → Water census → Census lens**. Pick **Notched** or **Smooth → See original**. Open **Field journal** and rotate the phone. The gold feather should stay clear of **Expand view**. Scroll inside the journal to browse places, or expand the picture for a wider view.

| At the carving | Goldrim | Claylight |
| --- | --- | --- |
| 400 × 320 · All places, 1× | [Before](before-match-1-0-400-all.jpg) | [After](after-match-1-0-400-all.jpg) |
| 400 × 320 · Cutouts, 1× | [Before](before-match-1-1-400-all.jpg) | [After](after-match-1-1-400-all.jpg) |
| 400 × 320 · Cutouts, 2× | [Before](before-match-2-1-400-all.jpg) | [After](after-match-2-1-400-all.jpg) |
| 421 × 320 · Landmarks, 1× | [Before](before-original-1-0-421-landmarks.jpg) | [After](after-original-1-0-421-landmarks.jpg) |
| 421 × 320 · Guided walks, 2× | [Before](before-original-2-1-421-walks.jpg) | [After](after-original-2-1-421-walks.jpg) |
| 469 × 320 · Journal closed | [Before](before-original-2-1-469-closed.jpg) | [After](after-original-2-1-469-closed.jpg) |
| 568 × 320 · Expanded postcard | [Before](before-original-1-1-568-expanded.jpg) | [After](after-original-1-1-568-expanded.jpg) |
| 320 × 568 · Back to Guided walks | [WebGL](before-webgl-320-before-walk.jpg) · [Canvas](before-canvas-320-before-walk.jpg) | [WebGL](after-webgl-320-before-walk.jpg) · [Canvas](after-canvas-320-before-walk.jpg) |

## Landscape

The [narrow screen test](../../../../qa/claylight_jar_narrow.py) covers 384 pairs. Both answers and both zooms visit all six journal filters, expansion and the closed journal at 400, 421, 450, 469, 470 and 568 px wide. Each runs at 320 px high with normal edges and again with Chrome reserving 44 px on each side and 21 px below.

* **224 views** previously needed up to 154 px of outer scrolling. All 384 now fit. Each comparison starts at the top of the panel and journal. The test invokes expansion and journal toggles through their buttons even when the old layout puts them below the screen.
* **5,784 control observations** include the toolbar, filter, view controls, pace and arrows. Every centre hit test passed. The previous build missed 1,384 centres and had 200 targets under 44 px. Claylight kept each target at least 44 × 44 CSS px, inside the safe edges, with no text overflow.
* **98 carving vertices** were projected through the rendered lens in each case. The tip cleared the bottom by at least 1.105 buffer pixels. The horizontal gap to the expand button was at least 3.318 CSS px, using the larger of the left and right distances from centre.

The compact layout now covers 400–699 px landscape touch screens up to 440 px high at this stop. The journal takes space from the sides of the scene. At 400 × 320 with simulated cutouts and **All places** open, the image buffer measures 106 × 72. Expansion restores a 310 × 189 view. All expanded buffers, camera positions and journal entry counts matched. The 470 and 568 px checks retained their framing.

## Preview and return

In portrait, save a 1× postcard, open it in **Postcards**, download the copy and close the preview. Return to **All places**, close the journal, return to the start and take **Notched**. Reopen the journal at 1× and choose **Guided walks**. The list now scrolls separately from the filter and search field. At 320 × 568 the filter moved from y = 169.5, outside the journal, to y = 232. Its height grew from 39 to 44 px. The expanded postcard button at 568 × 320 grew from 38 to 44 px.

The [story replay](../../../../qa/claylight_jar.py) adds 146 pairs across WebGL touch, Canvas touch and WebGL keyboard. Only the filter and postcard control changed in those frames. All three runs completed a walk, a return to the original view and a direct close and re-entry. All six downloaded PNG pairs matched byte for byte, including the [1×](after-webgl-320-jar.png) and [2×](after-webgl-320-jar-2.png) touch cards. These tests use Chrome with emulated touch and reduced motion. Physical phones and narrower landscape widths remain untested.

## Repeat

The [summary](tour.json) includes SHA-256 digests for 17 image pairs and the [raw measurements](records.json.gz). From the repository root, use Python 3.10 or newer for offline verification. Live capture also uses Playwright, Chrome and Pillow.

```powershell
python -B game/qa/claylight_jar.py verify
python -B game/qa/claylight_jar.py live --url http://127.0.0.1:5081
```

To compare two publications, capture each in `.local-check/claylight-jar`. The final command replaces the archive.

```powershell
python -B game/qa/claylight_jar.py before --url http://127.0.0.1:5081
python -B game/qa/claylight_jar.py after --url http://127.0.0.1:7298
python -B game/qa/claylight_jar.py seal
```
