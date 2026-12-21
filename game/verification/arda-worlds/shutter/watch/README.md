# Shutter · From the radio to the passenger

From **Explore world** choose **Visit front line → Crew mark**. The first stop is the [radio and mitt](after-radio-320.jpg). The [2× transmitter](after-shutter-320.jpg) shows the brass star beside the three brass bars. The mitt plate is outside this close-up. Select **Rescue watch** for [the side pane](after-watch-320.jpg) and [the actual lamp](after-lamp-320.jpg). This preserves the two original camera positions.

The [browser run](report.json) followed the same route on each release, restored the initial camera, opened the field journal and sector atlas, checked Then, Split and Now on all three views, and used **Visit view** from the crew photo. At every size the atlas and Explore text matched and the return restored the crew camera. The 320 px journal return surface grew from 288 × 69 to 288 × 88. The ordinary radio view gained 19 px in height at 390 px and 13 px at 740 px.

[Point samples](samples.json.gz) cover 1120 × 790, 320 × 568, 390 × 844, 740 × 360 and 915 × 412. The tests project the painted glove and star, radio shutter and lamp into the canvas, check for overlaid controls and sample their colours. Both radio visits show the new symbol at 1×. The passenger’s light at 2× remains clear at every tested size. These are point checks with simulated touch. [Both player ports](live.json) repeated the 320 px visit.

Run `python -B game/qa/shutter_watch.py verify`. With Chrome and Python Playwright, replace `verify` with a URL and an empty output folder for a new run.
