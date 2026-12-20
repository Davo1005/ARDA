# Rosevault · looking back at the moving player

[Gate sequence](north.webp) · [Workshop sequence](fired.webp) · [Per-frame measurements](exposure.json) · [Forward view](../../bluewire/oblique/index.html)

The same corner can reveal the two players at different times. At the north gate the stationary player already has more than ten high-contrast pixels of the approaching player at step zero. From the other side, the approaching player sees no part of the stationary rival until step three or four. The original 24 off-centre hits on invisible characters still require attention. No room code, wall or character changed.

## How to read the frames

The two sheets show the stationary player's WebGL view of the moving Wayfinder, both standing, at steps 0, 3, 6, 9, 12 and 15 in reading order. Each frame is 480 × 270. Both directions use the [recorded positions and headings](../../bluewire/oblique/observations.json.gz) from the original room attempts. The two sites retain the same map revision. Compare with the empty scene at the same instant. The first changed pixel may be clothing, a shadow or equipment. A stronger measurement requires at least ten pixels in which one RGB channel differs by 32 or more. Neither measurement demonstrates recognition by a person.

## Approaching player looking toward the corner

| Stationary rival | North gate, first colour | Workshop, first colour | First ten strong pixels, both sites |
| --- | ---: | ---: | ---: |
| Wayfinder, slot 19 | 3 | 3 standing, 2 crouched | 3–4 |
| Wayfinder, slot 18 | 3 | 3 standing, 2 crouched | 3–4 |
| Fitter, slot 19 | 4 | 4–5 | 4–6 |
| Signal, slot 19 | 4 | 4 | 4–5 |

All four combinations of standing and crouching were tested in both Canvas and WebGL. The first accepted shot at the centre in the original room trace stays at step 7 at the gate, 10 at the workshop with a standing observer and 11 there with a crouching observer. The wardrobe and slot comparisons are render tests. Only the original loadout supplied shot data.

## Stationary player looking at the approach

Both cameras show some colour at step zero at both corners. For the reverse view we sample the moving Wayfinder through the actual RivalMotion implementation. Feed a new position every third step and draw at 60 Hz. For the paired control, keep the sampled gait and substitute the exact room X, Z and yaw at each step. The reference camera and game time match in each pair.

At the workshop, ten strong pixels arrive at steps 3–4 with the exact pose and 5–7 with remote presentation. Every paired difference is two or three steps (about 33 to 50 ms). At the gate the threshold is already met at step zero in both views. These are local interpolation results with regular updates. A real network may add delay. Further work should compare the visible body alone and the held item to identify which part first emerges.

Run from the repository root against Northreed with Chrome, Python, Playwright and Pillow. The output contains 8 stance and corner cases × 16 steps × 6 views × 2 renderers = 1,536 image comparisons.

    python -B game/qa/northreed_glimpse.py $new "$scratch/glimpse"
