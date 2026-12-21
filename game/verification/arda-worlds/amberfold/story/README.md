# Rosevault · Which petal did the sorter catch?

Open [Rosevault](http://127.0.0.1:5081/?world=yerevan) and choose **Call train → Four → Four**. Find the loose petal below the arm. **Blue** steps back for a hint, **Look** returns to the close view and **Orange** takes the porters’ ticket to the punch. Continue with **Call box → Send 4 → 17**.

| Station view | Raincurl | Amberfold |
| --- | --- | --- |
| Sorter jaw at 2× | [Touch](before-webgl-320-captive-2.jpg) · [Desktop](before-webgl-1120-captive-2.jpg) | [Touch](after-webgl-320-captive-2.jpg) · [Desktop](after-webgl-1120-captive-2.jpg) |
| After Blue at 1× | [WebGL](before-webgl-320-teeth-1.jpg) · [Canvas](before-canvas-320-teeth-1.jpg) | [WebGL](after-webgl-320-teeth-1.jpg) · [Canvas](after-canvas-320-teeth-1.jpg) |
| Ticket punch | [Touch](before-webgl-320-ticket-2.jpg) · [Desktop](before-webgl-1120-ticket-2.jpg) | [Touch](after-webgl-320-ticket-2.jpg) · [Desktop](after-webgl-1120-ticket-2.jpg) |
| Train 17 | [Touch](before-webgl-320-sent-2.jpg) · [Desktop](before-canvas-1120-sent-2.jpg) | [Touch](after-webgl-320-sent-2.jpg) · [Desktop](after-canvas-1120-sent-2.jpg) |

## The two distances

The hint moves the camera back 3.35 m. **Look** restores both zooms exactly. On Amberfold, all eight **Look** returns matched the whole close frame pixel for pixel. At 1× on a 320-pixel screen, the hint still leaves only three warm pixels on WebGL and five on Canvas. **Look** brings the petal back to 17 and 15 respectively. The hint is easier to see at 2×. The smallest WebGL hint has no bright warm pixels.

| Warm pixels in the 288 × 137 frame | WebGL 1× | WebGL 2× | Canvas 1× | Canvas 2× |
| --- | --- | --- | --- | --- |
| At the sorter | 9 → 17 | 48 → 57 | 15 → 15 | 48 → 59 |
| After Blue | 0 → 3 | 10 → 19 | 1 → 5 | 7 → 17 |

Counts run from Raincurl to Amberfold. Among changed pixels, a warm pixel has red at least 32 above green and green at least 16 above blue. Bright warm pixels also have red at least 160. All 2,814 Raincurl and 2,815 Amberfold petal samples in the close postcards matched the [earlier browser trial](../../raincurl/rose/README.md) exactly. These measurements describe the images. They do not predict player choices.

| First postcard | 1× | 2× |
| --- | --- | --- |
| Sorter jaw, WebGL | [Before](before-webgl-320-captive-1.png) · [After](after-webgl-320-captive-1.png) | [Before](before-webgl-320-captive-2.png) · [After](after-webgl-320-captive-2.png) |
| After Blue, WebGL | [Before](before-webgl-320-teeth-1.png) · [After](after-webgl-320-teeth-1.png) | [Before](before-webgl-320-teeth-2.png) · [After](after-webgl-320-teeth-2.png) |

## What passed

The [recordings](tour.json) pair 208 visits. Each build ran [all 30 choices](../../bellflower/story/bellflower.json) with a keyboard at 1120 × 790 and emulated touch at 320 × 568. Both used Chrome with WebGL and again with WebGL unavailable. The four runs per build covered 12 exact returns, closing during a successful call and reopening, and four forward walks at the sorter. All stopped after release. The panel fitted without scrolling and touch choices measured at least 44 × 44 CSS pixels. Physical phones remain untested.

The [driver](../../../../qa/amberfold_story.py) checked actual call box geometry during the three-pulse failure and four-pulse success. Samples record elapsed milliseconds, the red component of each lamp and the visible segment counts for the two numbers. The reels hold 04 after three lamps. With the fourth lamp they roll to 17. Reduced motion goes straight to the result.

All 16 postcards per build were taken in the same click as the story choice. Each saved image matched the first canvas frame and retained its caption and footer. The archive holds SHA-256 digests for 40 pairs under `photos`. The `differences` fields count changes across each full postcard. A strong pixel changes by at least 32 levels in any RGB channel.

## Repeat

Use Python 3.10 or later and Pillow for `python -B game/qa/amberfold_story.py verify`. With Playwright and Chrome installed, repeat both WebGL paths on Amberfold with `python -B game/qa/amberfold_story.py live --url http://127.0.0.1:5081`.

To compare the two published builds, use the first two commands to write to `.local-check/amberfold-story`. The last command replaces this archive.

```powershell
python -B game/qa/amberfold_story.py before --url http://127.0.0.1:5081
python -B game/qa/amberfold_story.py after --url http://127.0.0.1:7294
python -B game/qa/amberfold_story.py seal
```
