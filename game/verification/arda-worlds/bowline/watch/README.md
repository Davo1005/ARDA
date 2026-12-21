# Twin sails · Framing the clue

Open [Spindle Quay](http://127.0.0.1:5081/?world=cape-town), choose **Explore world → Pass the scan**, then go back to the start. Advance three stops to **Crew mark** and magnify. The same pair of cream sails sits on each of the three water sacks. [Before](before-zoom-320.jpg) and [after](after-zoom-320.jpg) show why the first story view should stand up too.

| Chrome viewport | Tips inside the previous 2× view | Tips inside the new 2× view |
| --- | ---: | ---: |
| 320 × 568 | 2 | 6 |
| 390 × 844 | 6 | 6 |
| 740 × 360 | 2 | 6 |
| 915 × 412 | 2 | 6 |
| 1120 × 790 | 2 | 6 |

The [projection test](../../../../qa/bowline_watch.py) checks each triangular tip against the visible canvas and uses the browser hit test to detect any overlay. Counts describe framing. Each probe uses the final tip depth for both camera poses, so it isolates the 38 cm eye height correction. The separate [paint and silhouette checks](../checks/README.md) compare the actual meshes. Keyboard at 1120 and emulated taps at the other sizes all reached [Sail patches](after-patch-740.jpg), returned to the start, opened all three atlas comparisons and came back to [Twin sails](after-return-320.jpg) with the exact 1× pose and clue.

[Results](report.json) · [Coordinates](samples.json.gz) · [Both running ports](live.json)

Run `python -B game/qa/bowline_watch.py verify`. With Python Playwright and Chrome, supply the server URL and an empty output folder for a fresh recording. Run `seal` on the parent of two such folders named `before` and `after` to replace saved evidence.
