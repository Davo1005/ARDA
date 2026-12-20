# Coalclay · Which way through the gate?

[Compare both sides](../index.html) · [32 pairs](detail.json) · [48 walk views](../views/visibility.json) · [Six routes](../story/tour.json)

At the turn the arrow points left to the feather key. On the way back it points right to the kiln bowl. The seam and the cut through the eye tell the same story on both sides. Two examples show the shadowed side at 360 × 204.

| Loomshade | Reedwax |
|---|---|
| ![Standing before](before/narrow-turn-s-1x.webp) | ![Standing after](after/narrow-turn-s-1x.webp) |
| ![Crouching before](before/narrow-turn-c-1x.webp) | ![Crouching after](after/narrow-turn-c-1x.webp) |

## Read the measurements

For each pose render the scene, then omit the arrow, the seam or the cut eye in separate draws. The original sunlight texture stays in place. The earlier sign has no eye, making its omission a control. Count a pixel as strong if at least one RGB channel moves by 32 levels. The photos are lossless, at the original raster size. The viewer's 5× button enlarges existing pixels and the stance selector changes the actual in-game zoom.

| At 1× and 360 × 204 | Arrow before → after | Seam before → after | Cut eye |
|---|---|---|---|
| Toward the yard, standing | 74 → 110 | 39 → 85 | 78 |
| Toward the yard, crouching | 45 → 74 | 26 → 56 | 56 |
| Returning, standing | 82 → 116 | 53 → 102 | 91 |
| Returning, crouching | 57 → 80 | 38 → 66 | 60 |
| Smoothed toward the yard, standing | 77 → 114 | 45 → 83 | 86 |
| Smoothed toward the yard, crouching | 48 → 79 | 31 → 55 | 57 |
| Smoothed returning, standing | 81 → 117 | 49 → 82 | 99 |
| Smoothed returning, crouching | 60 → 82 | 34 → 60 | 68 |

Both arrow and seam gain strong pixels in all 32 pairs, including 2×, WebGL at 640 × 360 and Canvas at 640 × 360. The counts measure the contribution of each mark. Reading the direction in motion on a phone needs a separate test.

The [original walk](../../sunplume/README.md) supplied the camera positions. The key appears on update 717 standing and 1,401 crouching. Both values agree across releases. The key, copper and bowl measurements match at every one of the 48 viewpoints, including the [tile inspection](../views/after/inspect-s-1x.webp). The unchanged inspection also appears in the [small postcard](../story/after-webgl-320-still-tile.png). All six runs retried choices and restored the starting view. Timed JPEG samples can differ between runs. All three pairs of exported postcards match byte for byte.
