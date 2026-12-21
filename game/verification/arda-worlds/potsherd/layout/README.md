# Reed cuttings · expand button

Open **Reedline Conservatory → Save a bloom → Notice → Pipe → Wings → Two → Reeds**. At 320 × 568, the [upper control](original-320.jpg) hid part of the rightmost clay label. [Moving Expand down](final-320.jpg) leaves all three tags visible. The camera and zoom stay fixed. Use the lower button again to return to the regular frame.

The [test](../../../../qa/potsherd_layout.py) first tried the existing `data-upper-detail` hook through a private response override. A world and crew name match alone moved the button during the ordinary outpost visit too. At 1120 × 790 that puts its bottom edge 41.27 CSS pixels below the viewport. Adding `followingStory` confines the change to the Reeds story. The test then recorded both unmodified publications and compared the client hashes, camera poses, controls, label probes and layout with the private runs.

## Results

The table reports the smallest gap between Expand and the three projected tag rectangles in normal 2×. The gap uses the larger of horizontal and vertical separation in CSS pixels. A negative value means the rectangles overlap.

| Viewport | Upper control | Lower control |
| --- | ---: | ---: |
| 320 × 568 | [−12.56](original-320.jpg) | [+104.99](final-320.jpg) |
| 390 × 844 | [+86.57](original-390.jpg) | [+251.47](final-390.jpg) |
| 412 × 915 | [+101.17](original-412.jpg) | [+276.14](final-412.jpg) |
| 844 × 390 | [+301.93](original-844.jpg) | [+301.93](final-844.jpg) |
| 1120 × 790 | [+170.26](original-1120.jpg) | [+376.06](final-1120.jpg) |

[All 45 pairs](report.json) cover Pollen, Reeds, expand, grid on, grid off and zoom out, collapse, return via Pollen, the ordinary Reed cuttings visit and Nursery lamp. The 44 px control stays in bounds. Switches back to Pollen, crew and lamp restore the upper position. At 844 × 390 the normal Reeds panel still has 38 px of scrollable overflow. At 1120 × 790 the two non-story outpost canvases still extend 47.27 px below the viewport. Their Expand buttons stay visible at the top. These existing layout limits warrant a separate check.

The captures use Chrome with reduced motion, keyboard at 1120 and emulated taps at the other sizes. Geometry and RGB probes are compared before JPEG encoding. The archive uses photographs from the unmodified publications. A transient scroll indicator can vary in the private runs.

## Repeat

Run from the repository root with Python and Pillow. Only browser commands require Chrome and Playwright. The direct command leaves the publication and archive untouched.

```sh
python -B game/qa/potsherd_layout.py verify
python -B game/qa/potsherd_layout.py live --url http://127.0.0.1:7274 --scratch .local-check/potsherd-tour/recheck
```

To rebuild, supply the art preview followed by the corrected client. Only the seal command replaces the archive.

```sh
python -B game/qa/potsherd_layout.py capture --url http://127.0.0.1:7273 --final http://127.0.0.1:7274 --scratch .local-check/potsherd-tour/layout
python -B game/qa/potsherd_layout.py seal --scratch .local-check/potsherd-tour/layout
```
