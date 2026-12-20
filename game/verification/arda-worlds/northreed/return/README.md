# From the quay at 360 × 204

[Step through the approach](../index.html#motion) · [4 mm](thin.js) · [8 mm](frames.js) · [Other trial dimensions](trials.json)

Follow the return camera through 61 equally spaced positions from (8.22, −16.60) to (7.02, −19.00) with the lamp centre in view. Position 30 repeats the earlier [fixed witness](../../bluewire/lamp/trial/README.md). Each draw verifies clearance and floor support. This is a controlled camera path. The viewer plays it slowly and can pause on individual samples. The gold arrows sit outside the area under comparison. All stored pixels come directly from game renders.

For each position, compare the full picture with the same Bluewire camera. A strong pixel changes by more than 16 in any RGB channel. In the 4 mm Canvas build every pixel is identical to the old frame at positions 6, 7 and 14. The 8 mm release still contributes 5, 7 and 15 strong pixels there.

| Renderer and height | Minimum | Median | Maximum | Frames with no difference |
| --- | ---: | ---: | ---: | ---: |
| WebGL · 4 mm | 15 | 28 | 150 | 0 |
| WebGL · 8 mm | 18 | 48 | 246 | 0 |
| Canvas · 4 mm | 0 | 20 | 113 | 3 |
| Canvas · 8 mm | 5 | 37 | 207 | 0 |

The private Canvas sweep varied depth at 4 mm and tested 6, 8, 10 and 12 mm heights. A deeper 4 mm strip also vanished three times. The 6 mm bar vanished at position 6. All taller bars had a measurable signal throughout. To limit lost target area, choose the smallest height passing this approach. Rebuilding at 8 mm reproduced all 61 strong counts from that preview. At the fixed witness, Canvas has 37 strong columns with a largest internal gap of three columns. Elsewhere a gap can reach 16. Some samples still show a fragment. This test cannot establish recognition on a handset.

Each lossless sheet has eight columns of 360 × 204 images. Read left to right, starting at zero. The last three cells are unused. Both builds produced identical Bluewire sheets. Use the old and trial origins with the return script first, preserve its output, then repeat from the same baseline against the release. The offline viewer uses the 4 mm sheets under the thin suffix. The private trial script reads the 4 mm server and the trial capture folder. It only overrides the lamp module inside that test page.
