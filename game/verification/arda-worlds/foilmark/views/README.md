# Salt Archive · Find the copy from either side

[Open the comparison](../index.html) · [Cameras, colours and photo hashes](capture.json) · [Capture script](../../../../qa/foilmark_views.py)

The [earlier trial](../../latchmark/slip/README.md) stood forward of the rubber. Its paper was difficult to see on the west and east approaches. The final printing stays within the original profile. A cut corner, blue crystal and interrupted red band join the two narrow tags to the survey. The six punches on the paper become three on each return.

| Looking toward cabinet 19 | Latchmark | Paper alone | Foilmark | Strong changes from adding tags on narrow WebGL |
|---|---|---|---|---:|
| Front | [Before](webgl-before-front.webp) | [Study](webgl-paper-front.webp) | [After](webgl-after-front.webp) | 0 |
| A2 start | [Before](webgl-before-south.webp) | [Study](webgl-paper-south.webp) | [After](webgl-after-south.webp) | 0 |
| West | [Before](webgl-before-west.webp) | [Study](webgl-paper-west.webp) | [After](webgl-after-west.webp) | 531 |
| East | [Before](webgl-before-east.webp) | [Study](webgl-paper-east.webp) | [After](webgl-after-east.webp) | 1099 |
| Corner | [Before](webgl-before-near.webp) | [Study](webgl-paper-near.webp) | [After](webgl-after-near.webp) | 3198 |
| Left side | [Before](webgl-before-left.webp) | [Study](webgl-paper-left.webp) | [After](webgl-after-left.webp) | 1397 |
| Right side | [Before](webgl-before-right.webp) | [Study](webgl-paper-right.webp) | [After](webgl-after-right.webp) | 1561 |

Each number counts pixels with at least 32 levels of change in one colour channel between the study and the release. This includes the bevel and backing. The seven standing cameras were rendered twice each on WebGL at 800 × 450 and 360 × 204, and on Canvas at 640 × 360. Each saved WebP is lossless. The paper alone leaves both direct side views unchanged. The tags leave both straight-on shots unchanged. For opponent visibility and actual shot results see the [occupied runs](../routes/README.md).

To repeat, supply the previous and current server URLs to `python -B game/qa/foilmark_views.py capture --before URL1 --after URL2 --out FOLDER`. Both releases must be available. The study disables the returns within one browser page.
