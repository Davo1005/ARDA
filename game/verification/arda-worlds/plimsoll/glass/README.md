# Plimsoll · Three levels through the glass

**Explore world → Visit front line → Visit crossing → Visit outpost → Crew mark → 2×**. The earlier camera crouched to inspect a low panel. Standing up revealed all three levels but left the highest float under the expand button. The guided close-up now places the eye at 1.55 m. Both sides of the tank rack use the same 1.493, 1.383 and 1.579 m water heights.

| 320 × 568 | Initial camera | Standing trial | Final |
|---|---|---|---|
| Normal 2× | [One level](before-detail-320.jpg) | [Button overlap](trial-320.jpg) | [Three clear](after-detail-320.jpg) |
| Surface | 288 × 136 | 288 × 175 | 288 × 175 |
| Tick and limit points in clear view | 3 of 18 | 15 of 18 | 18 of 18 |

[Sample results](report.json) cover 1120 × 790, 320 × 568, 390 × 844, 740 × 360 and 915 × 412. Each visit includes the normal and expanded views at both magnifications, Twin gauges, the return to Glass dome and the return to the original camera. The correction is specific to the guided 2× view. Manual movement and the original 1× pose are retained.

The [observations](samples.json.gz) project three float centres, fifteen white tick positions and three gold limits using the actual camera and backing surface. A point must be inside the frame and hit the canvas in the document. The float centres must also show red in the final render. These checks measure visibility at specific points. They do not measure reading speed. The dial view is a route control. [Both local ports](live.json) repeated the smallest portrait test.

Run `python -B game/qa/plimsoll_glass.py verify` at the repository root. With Chrome and Python Playwright, substitute a server URL and a fresh directory for `verify` to take new measurements.
