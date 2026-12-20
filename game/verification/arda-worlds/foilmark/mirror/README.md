# Parallax · Three mirrors at the turn

[Original views](../parallax/README.md) · [Study cameras](trial.json) · [Browser override](../../../../qa/foilmark_mirror.py)

At 2× the clue asks players to follow triangles in the snow. The largest view cuts off the ground. A second problem appears at Mirror crates at 1×. Two surfaces share the same plane and produce stripes along the left edge of the dark panel. Compare the following live-browser captures. The change is private to two test tabs.

| Camera | 360 × 740 | 1120 × 790 |
|---|---|---|
| Mirror lane 2× | [Original](../parallax/360-lane-2x.webp) · [Study](360-lane-2x.webp) | [Original](../parallax/1120-lane-2x.webp) · [Study](1120-lane-2x.webp) |
| Mirror lane 1× | [Original](../parallax/360-lane-1x.webp) · [Study](360-lane-1x.webp) | [Original](../parallax/1120-lane-1x.webp) · [Study](1120-lane-1x.webp) |
| Mirror crates 2× | [Original](../parallax/360-wax-2x.webp) · [Study](360-wax-2x.webp) | [Original](../parallax/1120-wax-2x.webp) · [Study](1120-wax-2x.webp) |
| Mirror crates 1× | [Original](../parallax/360-wax-1x.webp) · [Study](360-wax-1x.webp) | [Original](../parallax/1120-wax-1x.webp) · [Study](1120-wax-1x.webp) |

![Three small gold triangles over three identical mirror symbols on the right end of the rack](1120-lane-2x.webp)

During Sunletter fitting the driver replaces the overlapping steel and rubber faces on block 7 with an open steel surround and a bevel. It draws the same symbol three times. The wax seal remains the only answer to the question about the missing letter. The fitting adds 19 faces. The screenshots share camera positions, clues and view rectangles. Snow and button focus can vary.

Repeat with `python -B game/qa/foilmark_mirror.py http://127.0.0.1:5081 --out FOLDER` on Foilmark with Chrome and Playwright. Test Canvas, both routes around the post, all dial answers, actor masks, shots and frame costs before shipping. Nothing in this study changes the player files.
