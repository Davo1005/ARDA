# Resonance · from the music stand to the maker’s bench

This survey records the existing walk before any workshop changes. The third stop opens on the [score](score.webp). Turn left, leave through the [side gate](gate.webp), turn right along the [lane](lane.webp) and enter beneath the [instrument sign](sign.webp). The [bench](bench.webp) is on the right. At 2× the open body shows [three braces](braces.webp) and the finished instrument shows [four strings](strings.webp). Leave by the [cross-street door](exit.webp).

## Suggested art work

1. **Make the right turn visible.** From the score the first left arrow is at the edge of the frame. Facing the gate, the eye meets a blank retaining wall. Paint a human musician extending the AI relay’s four equal pulses into five unequal amber notes. Carry the fifth note right toward the instrument sign. The east face at X −29.04 gives a clear backdrop.
2. **Show what the maker preserves.** The board behind the two instruments has a large dark gap. Sketch a brace and a winding key in chalk beside the central square. Keep the three braces and four independent strings clear in the close-ups.
3. **Link the exit to the repair hall.** The cross-street door frames a second plain wall. Repeat the fifth note around the left corner toward the yard entrance. Check the reverse approach before changing any sign.

## Check the route

[Camera records](cameras.json) include the actual third-stop origin, waypoints, map revision and eight standing 640 × 360 WebGL views. The Explore camera completed the 20.8182 m path in both directions, standing and crouched. All four runs held forward between turns with 60 Hz steps shortened at waypoints, without jumps, sliding or a blocked step. These are local Explore checks. No multiplayer or bot claim is implied.

With Chrome, Playwright and Pillow available, run from the repository root against the published Spokeguard build.

```sh
python game/qa/ferrule_scout.py http://127.0.0.1:5081 .local-check/ferrule-scout
```
