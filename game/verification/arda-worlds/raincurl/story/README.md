# Coil Market · The makers’ receipt

Open [Coil Market](http://127.0.0.1:5081/?world=tokyo) and choose **Carry mail → 07 → Down → Left → Wings → Post**. The gold seal slips into the hand slot. A receipt comes out with three red stamps. Follow their curved handles to **Umbrellas** or try **Kites → Receipt** to see the hint.

| In the game | Quaymark | Raincurl |
| --- | --- | --- |
| Sealed envelope | [320](before-webgl-320-safe-2.jpg) · [1120](before-webgl-1120-safe-2.jpg) | [320](after-webgl-320-safe-2.jpg) · [1120](after-webgl-1120-safe-2.jpg) |
| Post at 2×, feed complete | [320](before-webgl-320-sent-2.jpg) · [1120](before-webgl-1120-sent-2.jpg) | [320](after-webgl-320-sent-2.jpg) · [1120](after-webgl-1120-sent-2.jpg) |
| Wrong stall | [320](before-webgl-320-kite-2.jpg) · [1120](before-webgl-1120-kite-2.jpg) | [320](after-webgl-320-kite-2.jpg) · [1120](after-webgl-1120-kite-2.jpg) |
| Receipt at 1× | [WebGL](before-webgl-320-check-1.jpg) · [Canvas](before-canvas-320-check-1.jpg) | [WebGL](after-webgl-320-check-1.jpg) · [Canvas](after-canvas-320-check-1.jpg) |
| Delivery | [320](before-webgl-320-delivered-2.jpg) · [1120](before-webgl-1120-delivered-2.jpg) | [320](after-webgl-320-delivered-2.jpg) · [1120](after-webgl-1120-delivered-2.jpg) |

## Both routes

The [recordings](tour.json) compare 172 stops on each build. Each 43-step run follows the [Quilltip routes](../../quilltip/story/tour.json). Chrome used emulated touch at 320 × 568 and keyboard at 1120 × 790. Both ran with WebGL and again with WebGL unavailable to exercise Canvas. A physical phone remains untested.

- With motion enabled, the courier tried gate 70, the wrong seal direction, the square stamp and the sorter before posting at 2×. Two wrong-stall visits led to a receipt and a replay. Both paths reached the makers.
- With reduced motion, the courier went straight to the makers at 1× and returned to the receipt. Its three stamps appeared on the first frame.
- Each run restored the starting view three times and reopened after closing at the hand slot. At the van, holding the forward button or W moved the camera at least a metre. Release brought it to a stop. A separate ten-step probe found 2.129 m of initial clearance.
- The positions of the title, story controls, clue, frame, zoom, postcard, close and return controls, movement hint and touch controls matched. The story choices passed centre hit tests and measured at least 44 × 44 pixels on touch. No panel overflow or script errors were recorded.

## Paper and postcards

The [driver](../../../../qa/raincurl_story.py) records the actual paper faces sent to the renderer during the public tour. Each sample stores elapsed milliseconds, the ink border’s vertical span in metres and five counts grouped by the red component of the ink. These groups track the two envelope folds, wax, coloured bars, cream paper, perforations and the red and gold canopies independently of the dark handles. The checks follow the tip and feed as the letter disappears and the receipt emerges. They allow two micrometres on the vertical span for rounding.

The first animated **Post** reached the fully extended receipt in each run. The recordings contain 461 frames of these feeds on Quaymark and 463 frames on Raincurl. Both replays showed a fresh envelope. The **Receipt** command skipped directly to the fully extended paper.

The postcard button ran in the same click as the choice, before another animation frame. Each build saved 16 PNG files. The saved scene matched the canvas byte for byte in RGB. Focus stayed on the view. The footer shows **ARDA**, **Coil Market** and **Hand slot**.

| First frame at 320 | Quaymark | Raincurl |
| --- | --- | --- |
| Animated Post at 2× | [WebGL](before-webgl-320-sent-2.png) · [Canvas](before-canvas-320-sent-2.png) | [WebGL](after-webgl-320-sent-2.png) · [Canvas](after-canvas-320-sent-2.png) |
| Receipt at 2× | [WebGL](before-webgl-320-check-2.png) · [Canvas](before-canvas-320-check-2.png) | [WebGL](after-webgl-320-check-2.png) · [Canvas](after-canvas-320-check-2.png) |
| Reduced motion Post at 1× | [WebGL](before-webgl-320-sent-1.png) · [Canvas](before-canvas-320-sent-1.png) | [WebGL](after-webgl-320-sent-1.png) · [Canvas](after-canvas-320-sent-1.png) |
| Receipt at 1× | [WebGL](before-webgl-320-check-1.png) · [Canvas](before-canvas-320-check-1.png) | [WebGL](after-webgl-320-check-1.png) · [Canvas](after-canvas-320-check-1.png) |

The `photos` keys hold SHA-256 digests for 44 pairs with `before-` and `after-` prefixes. The `differences` fields compare the two PNG files, counting RGB changes of at least 32 levels in any channel as strong. The four animated first frames matched exactly despite tiny timing differences. On each of the 12 fully extended cards, only three narrow bands changed. The `bands` entries give left, top, right and bottom in pixels with right and bottom excluded. At least four unchanged columns separate adjacent bands. At 1× in the 288 × 136 **Receipt** view, 51 WebGL pixels and 48 Canvas pixels changed. Every postcard footer matched pixel for pixel.

## Repeat

Use Python 3.10 or later and Pillow to run `python -B game/qa/raincurl_story.py verify`. With Chrome and Playwright installed, run `python -B game/qa/raincurl_story.py live --url http://127.0.0.1:5081` to repeat both WebGL input paths on Raincurl.

To make a new comparison, run the two published builds locally. The first two commands write to `.local-check/raincurl-story`. The last updates this archive.

```powershell
python -B game/qa/raincurl_story.py before --url http://127.0.0.1:5081
python -B game/qa/raincurl_story.py after --url http://127.0.0.1:7292
python -B game/qa/raincurl_story.py seal
```
