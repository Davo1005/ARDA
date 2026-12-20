# Sunplume · The potters’ lost feather

[Open the shutters and compare the route offline](index.html) · [Watch the animation](film/sunplume.webp) · [Play Coalclay locally](http://127.0.0.1:5081/?world=gyumri)

[![The repaired tile on the drying rack](film/whole.webp)](story/webgl-1120-motion-tile.png)

The AI diverted power from the three kilns. The potters have enough for one firing. The cream jar carries the clue for repairing their hoopoe.

## How to play

1. Choose **Skip trailer → Explore world → Light a kiln → Find key → Trace power → Follow reel → Feather → Right kiln → Turn key**.
2. Take the new third option, **Tile**. Tap the eye or select **Open**. Match the thread on the jar to a feather on the tray. The left and right feathers each show which stitch is missing. Try again or go back to the jar.
3. The middle feather has three stitches. Tap it or press **2**. Follow the copper into the socket. The wing lifts as each stitch catches the light. With reduced motion the final position is immediate.
4. Save **Sunbird tile**. **Replay** repeats the repair, **Rack** returns to the original shelf and **Kiln** goes back to the lit firebox. You can still close the vents, check the two unlit doors or restart the firing.

## A walking clue in each direction

| View | Detent | Sunplume |
| --- | --- | --- |
| Gatehouse toward the drying yard | [Before](views/before/turn-s-2x.webp) | [After](views/after/turn-s-2x.webp) |
| Return to the ramp | [Before](views/before/retrace-s-2x.webp) | [After](views/after/retrace-s-2x.webp) |
| Regular shelf | [Before](film/before-rack.webp) | [After](film/after-rack.webp) |
| Tile inspection position | [Before](film/before-stand.webp) | [With the seal closed](film/seal.webp) |

At the corridor entrance the bowl has gone out of view and the key is still hidden. The new sign adds 876 high-contrast pixels in the standing 1× view. The return sign adds 1,006 from the other side. The first two copper pixels on the outward walk appear at tick 715. That is earlier than the clear line to the central quill at 728. [Compare the 48 pairs](views/README.md) at both heights and zooms. A visible sliver does not establish recognition.

Both signs sit 16 cm higher than the prototype. The lower position intersected eight successful shot paths. The final one clears all 936 grazing lines. Both builds agree on [88 actual room shots and 13,232 movement ticks](routes/README.md). Two blocked lines near the rear of the jar van still lack a matching visible surface in both releases. Both teams reached every stop. On the additional scripted route, the bots touched the van four times in total before replanning. A control with two goals moved 35 cm away from the corner cleared all 42 goals with no retries. That control is confined to the test.

## Verification

- [Six story runs](story/tour.json) cover the two zooms, both mistakes, replay, exit, keyboard, emulated taps, WebGL and Canvas at 320 and 1120 CSS pixels. Three downloaded postcards match their frames. [The original kiln tour](rekindle/rekindle.json) retains all 54 camera visits. On a 320 × 568 viewport the third choice shortens the lit scene by about 11 CSS pixels. Its controls remain accessible.
- [The film](film/film.json) preserves 137 distinct images after lossless decoding. All 181 sampled poses produced finite vertices and left the active match unchanged. Motion and reduced motion settle on identical frames. The tile and shutters only appear during inspection.
- [The inspection benchmark](film/cost.json) measures 800 × 450 High, 2× in desktop Chrome. In 306 frames of the repair, median time through readback was 6.4 ms and the 95th percentile was 10.5 ms. No sample exceeded 40 ms. The idle rack measured 3.9 and 4.2 ms. Physical phones remain untested.
- [The three-round replay](checks/replay.json) and [four-round repeat](checks/reverse.json) both recorded a higher static GPU median with the signs. The direction of the whole-frame p95 change reversed between runs. A device check is still open.
- [The gameplay suite](checks/README.md) covers both teams on all 24 maps, 150 cover positions, 2,368 bot visits, 22 walks, saved audio preferences and 1,800 actor masks. [All 144 atlas images](atlas.json) are unchanged. [Both local ports](live.json) passed the new story and postcard checks. [Release hashes](release.json) identify the five changed assets. [Repeat the checks](../../../../context/TECHNICAL.md#sunplume-checks).
