# Cloudbell floor inlay · matched views

Start with [the distant approach at 2×](after/far-2x-webgl-360.webp), [the arch at 1×](after/arch-1x-webgl-360.webp) and [the way back at 1×](after/centre-1x-webgl-360.webp). The [overhead inspection](after/overhead-2x-webgl-640.webp) shows where the marks sit relative to the cabinet, turn and doorway.

## Reading the archive

Each filename gives the camera, zoom, renderer and width. The folders contain 160 lossless WebP captures.

| Folder | Floor | Frames |
|---|---|---:|
| [before](before/poses.json) | Haulback, long carved sprig | 64 |
| [short](short/poses.json) | Haulback with the centred trial from `haulback_edge.py` | 32 |
| [after](after/poses.json) | Frond, inlaid sprig and brass seed husk | 64 |

The two published versions run at 360 × 204, 640 × 360 and 960 × 540 in WebGL and at 960 × 540 in Canvas. The Canvas output includes the game's normal 640 × 360 internal world render. The short trial covers both smaller WebGL sizes. Its poses record the base revision and a separate SHA-256 for its intercepted `wayfern.js`, with line endings normalized to LF. All other assets came from the same Haulback server as the original.

| Camera | Position (X, Z) in metres | Looking towards |
|---|---|---|
| far | 19.4, 3 | Turn through east arch |
| arch | 14.5, 3 | Turn past cabinet |
| inward | 12.19, 3.02 | Turn from threshold |
| bend | 8, 3 | Centre |
| centre | 0, 0 | Turn |
| outward | 4.4, 1.65 | Turn from inside |
| return | 8, 3 | Arch |
| overhead | 7.2, 2 | Down, with +Z up in the frame |

Seven views use the standing player camera, a fixed 4,500 ms clock and the actual game zoom. There are no actors, equipment or HUD. The closest camera centre is 1.206 m from a block in the layout. The script tests planar distance to each block rectangle and rejects distances under 0.45 m. This point check does not test traversal.

The overhead sheet is a separate geometry inspection. A rotated copy of the floor, courtyard, ground, drain and cabinet puts the camera 15.6 m above the floor. The light rotates with the meshes. Faces reaching 2 m or higher and view-dependent decorations are omitted. The same two renderers draw this cutaway. It is not a playable camera.

## What the player sees

On the way in, the arch-side sprig now points to the diamond. The brass husk on the threshold stands apart from the sprig. Compare [the long approach](before/far-2x-webgl-360.webp), [the provisional cut](short/far-2x-webgl-360.webp) and [the final inlay](after/far-2x-webgl-360.webp) at 360 × 204. A crossbar shadow still crosses the foliage. The amber tip remains on the open tile.

Of 64 long-to-final pairs, 60 changed and 56 have at least one change of 32 levels or more. The provisional-to-final comparison changed in 20 of 32 pairs. At the arch at 1× in WebGL 360, the latter comparison changes 919 pixels, including 804 by at least 32 levels.

The viewpoint matters. Past the threshold, the altered east mark drops below the inward view. The [1× return](after/return-1x-webgl-360.webp) shows part of the new husk at the bottom of the frame. At [2× from the same point](after/return-2x-webgl-360.webp) the floor mark is outside the crop. All four long-to-final return views at 2× are identical.

## Reproduce

Run from the repository root with Pillow, NumPy, Playwright and Chrome. Use separate published Haulback and Frond servers. Rebuild the provisional source with the first command if needed.

```powershell
python game/qa/haulback_edge.py http://127.0.0.1:5081 .local-check/haulback-landing .local-check/haulback-edge
python game/qa/frond_views.py --before http://127.0.0.1:5081 --after http://127.0.0.1:6922
python game/qa/frond_views.py --verify
```

The last command runs offline. It checks every label, pose, dimension and WebP digest and recomputes [compare.json](compare.json). Each row compares long to final RGB. On shared sizes `shortToFinal` also compares the provisional view. `pixels` counts changed pixel locations. `delta32` counts pixels with a change of at least 32 in any channel. Bounds use top-left coordinates with exclusive right and bottom edges. Every image is checked against the uncompressed RGB capture at export. Changes in tile shading can contribute to these counts, so they measure image differences only.
