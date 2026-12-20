# Sunplume · from the ramp to the drying rack

Look west from the deck. The golden bowl sits above the twin windows. Its flame slips out of view on the descent. The rack key is still hidden behind the van. The new gatehouse pair fills this gap. Three copper stitches bridge the bowl and key. The arrow points to the key on the outward walk and to the bowl on the return.

## What appears first

On both teams’ 60 Hz outward walks, the original marks kept the same first visible pixels across both builds. The figures below held at 1× and 2×, in regular daylight and with the shadow detail pass disabled.

| Outward stance | First dark key edge | First copper | Direct line to central quill |
| --- | ---: | ---: | ---: |
| Standing | 713 | 715 | 728 |
| Crouching | 1393 | 1395 | 1424 |

At standing tick 715 the copper occupies just two pixels at 1× and eleven at 2×. At crouched tick 1395 it occupies one and six. These are first changes in the image. They do not establish human recognition. The room test checks the central quill, so an outer vane can be visible while the centre stays blocked.

The bowl appears when the outward camera turns west at tick 1. From **deck**, the standing 1× bowl contributes 1,785 high-contrast pixels. At **entry**, the original bowl and key are both absent. The new yard sign contributes 876 high-contrast pixels there. On the reverse walk the key is visible at tick 0 and leaves the view as the player turns away at tick 1. The new ramp sign contributes 1,006 high-contrast pixels at **return**. Look back from the deck to see the original bowl again.

## Photographs

The 48 pairs use WebGL at 640 × 360. File names combine the pose, standing or crouched stance (`s` or `c`), and real Explore magnification (`1x` or `2x`). Both folders contain lossless WebPs verified against the original decoded canvas. No outlines, text or crops were added.

| Pose | View |
| --- | --- |
| east-ramp, deck | Walk west from the start and top of the ramp |
| entry, corridor | Walk into the lane and past the east plaque |
| turn, retrace | Look at the respective gatehouse plaque from the lane |
| edge, jar | Walk towards the van before and after the rack appears |
| inspect | Stand at the new display camera with the puzzle closed |
| return, east | Walk back toward the deck |
| return-bowl | Turn and look at the bowl from the deck |

The glances at the gate use different stand-off distances for the two stances to accommodate eye heights. The near wall screens part of the bowl rim on the crouched outward glance. The route itself never moves to improve framing.

## Measurement

The script projects opaque world triangles onto the rack plane for every earlier outward tick. It skips a frame only if they cover the entire projected key. It then compares consecutive rendered frames until copper appears. Both teams use identical native poses from the first possible rack sighting onward and throughout the reverse walk. The script asserts equality before sharing those samples. Photographs show the Cyan walk. The resting display pose uses the supplied fixed coordinates.

In `visibility.json`, `key` isolates all 52 triangles of the forged mark including its dark silhouette. `copper` isolates its 28 bright metal triangles. `bowl` isolates the vessel and flame, excluding the blue backing. `yard` and `ramp` cover each whole plaque. The diagnostic draw collapses those triangles in the WebGL buffer, retaining the other surfaces, shadow map and draw order. `pixels` counts changed RGB samples. `strong` counts samples with a change of at least 32 in any channel. `box` is the enclosing left, top, width and height. `plain` repeats the check with environment detail set to zero. There is one authored daylight direction.

The matched original marker masks agree at all 48 photographs. The separate `changes` records compare the entire photographs across builds, including small differences away from the signs. Five pairs without a visible plaque have unrelated colour differences. One pixel at **jar-s-1x** reaches the 32 threshold. Use the isolated masks to read the marks. An initial browser comparison at standing tick 713 also changed pixels outside the projected copper. A fresh pair at that pose confirmed zero exposed copper. The script retries such an invalid pair and fails if it recurs.

## Repeat

Use Python with Pillow and Playwright, Chrome, and local Detent and Sunplume builds. Run from the repository root with the shared verified route archive.

```powershell
python game/qa/sunplume_views.py http://127.0.0.1:5081 http://127.0.0.1:6982 game/verification/arda-worlds/sunplume/routes/walk.json.gz .local-check/sunplume-replay
```
