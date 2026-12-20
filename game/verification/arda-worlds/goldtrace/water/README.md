# Breakwater • delivered water on the tug

**Private browser study.** In [the published game](../tug/README.md) the controls confirm delivery while the wheelhouse stays unchanged. The trial places a cream and cyan drop above two short waves in the empty window left of the fish. It appears only on the delivered *Transfer hose* visit. The game files and server remain unchanged.

| Viewport | Fish ready | After raising the flag | Changed WebGL pixels | Changed Canvas pixels |
|---|---|---|---:|---:|
| Touch 360 × 740, 2× | [Ready](360-hoist-2x.webp) | [Water](360-water-2x.webp) | 496 | 442 |
| Touch 360 × 740, 1× | [Ready](360-hoist-1x.webp) | [Water](360-water-1x.webp) | 141 | 118 |
| Keyboard 1120 × 900, 2× | [Ready](1120-hoist-2x.webp) | [Water](1120-water-2x.webp) | 4,635 | 4,986 |
| Keyboard 1120 × 900, 1× | [Ready](1120-hoist-1x.webp) | [Water](1120-water-1x.webp) | 1,216 | 1,454 |
| Keyboard 1920 × 1200, 2× | [Control](../tug/1920-hoist-2x.webp) | [Measurements](comparison.json) | 7,411 | 8,105 |
| Keyboard 1920 × 1200, 1× | [Control](../tug/1920-hoist-1x.webp) | [Measurements](comparison.json) | 1,931 | 2,291 |

The WebPs show the normal WebGL view with controls. At 1120 the second choice disappears on delivery and the canvas grows from 1044 × 662 to 1044 × 738. To isolate the paint we replayed the delivered frame at the same timestamp and size with the signal off, on, then off again. Each pass ran on WebGL and the forced Canvas fallback. No control frame drifted. All changed pixel centres fell inside the projected glass polygon, leaving the fish, hourglass and frame untouched.

At 360 and 1920 the game canvas kept its size. The initial view matched the [original captures](../tug/photos.json) exactly. Raising the flag changed the same number of pixels as the isolated WebGL test. On all three screens lowering the flag cleared the signal. Returning to start and replaying the fish choice restored every original canvas pixel at both zooms. The game area of each of the six saved PNG postcards matched the delivered frame pixel for pixel.

## Integration path

1. In the Explore camera's `renderPose` in `client.js`, copy the pose with `tugWater: true` only when `inspectionArena.world === "harbor"` and `detail?.signal === "water"`. The tag belongs to the current view. Lowering the flag and leaving the story need no saved state.
2. The [paint function](../../../../qa/goldtrace_water.js) supplies 20 opaque faces, 65 triangles, through Harbor's `viewFaces` callback. It creates them on first use. Their local axes follow `frontline-folio` glass face 459, with 6–12 mm of depth separation. Both renderers use the existing depth path. The test checks the callback returns no faces on the far side of the glass, during active play or without the tag.
3. If adopted, retain the existing scene composition and verify both renderers against a fresh publication. This test only replaces the responses to two module requests inside isolated Chrome tabs. The guard checks call the callback directly. They do not simulate a live match.

## Reproduce

From the repository root run `python -B game/qa/goldtrace_water.py verify` with Pillow and Playwright installed. The [driver](../../../../qa/goldtrace_water.py) verifies the paint and screenshot hashes, compares the saved camera and canvas records and checks the measurements. For a fresh run against a local Goldtrace server use the command below.

```powershell
python -B game/qa/goldtrace_water.py capture --url http://127.0.0.1:7251 --out .local-check/water-repeat
```

The 2× runs used normal motion. The 1× runs used reduced motion to suppress random rain. Touch used Chrome emulation. Readability on a physical phone remains untested.
