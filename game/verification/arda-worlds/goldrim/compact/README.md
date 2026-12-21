# A short screen at the jar

[Before](before-568-0-all.jpg) and [after](after-568-0-all.jpg) at 568 × 320. With the journal open, the old panel extended 177 px below its scroll window. The new drawing buffer is 303 × 137 instead of 502 × 62. The visible frame including its border is 305 × 139. Only the journal needs to scroll.

The [72 paired cases](results.json) use a touch browser rotated from portrait at the original jar at 1×. At 470, 479, 480 and 568 px we checked all six filters and the closed journal. At 520, 640, 667 and 699 px we checked **All places** and closed. Each case ran with normal edges and again with simulated 44 px side and 21 px bottom insets.

All 72 previously scrolling panels fit. All eight **Landmarks** samples fit without clipping button text after the thumbnails shrank to 64 × 39. The smallest measured bottom margin was 1.105 drawing pixels. The test checks the outer panel, inset positions, toolbar labels, movement buttons, filter height, scroll reach and the projected carving. Movement and both zooms are covered separately in the [story test](../story/README.md).

The 470 px floor leaves room for buttons with the simulated side insets. Smaller landscape windows use the previous scrolling layout. This is a desktop Chrome emulation. A phone with a system keyboard or variable browser bars may have less usable space.

Run `python -B game/qa/goldrim_compact.py verify` with Python Playwright installed. To recapture against two local publications use `capture --before http://127.0.0.1:7297 --after http://127.0.0.1:7296` with Amberfold and Goldrim respectively. This overwrites the comparison files.
