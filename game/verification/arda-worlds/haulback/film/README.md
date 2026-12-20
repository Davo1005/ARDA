# Kestrel Cableway · Bringing the car home

[Watch the 12-second rescue](haulback.webp) · [Compare the parked car and landing](comparison.webp) · [Inspect the readings](replay.json)

The winch lookout faces the suspended car, the two shutters and the striped landing. The left half of the comparison shows the ordinary parked car from the previous build. The right half shows the end of the optional Explore sequence. Both halves use the same WebGL camera at 2×.

| Film time | In-engine view |
| --- | --- |
| 0–3 s | The passenger signals short, long, short. |
| 3–4 s | The shutters close over the scanning eye. |
| 4–4.85 s | The return line tightens while the car holds position. |
| 4.85–10.1 s | The car rolls from segment 18 to segment 6 of 48 and settles at the platform. |
| 10.1–12 s | The landing lights turn green. |

The silent film uses the actual lookout from the field story. WebGL rendered 203 samples at 960 × 540, with 50 ms steps and a held last frame. The lossless WebP is decoded and checked against the original RGB frames and durations, including merged repeats. The sequence skips the input wait. The stills also include the [brake alarm](webgl-2x-alarm.webp).

## What was checked

- The parked relay has 1,783 faces, with 588 used for the moving car. The original vertices and faces match across builds. Returning from the exhibit restores the original pixels in WebGL and Canvas at 1× and 2×. The pose is X −5, Z −36, eye 7.29 m, yaw 0.594 radians.
- The 6,100 ms endpoint and reduced-motion travel both match the held landing in all four views. The photo names combine renderer, zoom and stage. The 24 individual WebPs use quality 94. All equality checks use the captured frames before compression.
- At 1,221 positions spaced 5 ms apart, the lowest sampled cabin underside stayed at least 36.1 mm above the platform snow lip. The smallest vertical separation from the old zinc roof was 174.8 mm. The probe clips the roof triangles to the moving underside in plan and compares heights at each clipped corner. These are sampled checks of the snow lip and zinc panels. They do not certify every fitting on the route.

## Reproduce

Use Python, Playwright, desktop Chrome and Pillow with animated WebP support. Run the [capture script](../../../../qa/haulback_film.py) from the repository root with the previous and current games running.

```powershell
python -B game/qa/haulback_film.py http://127.0.0.1:5081 http://127.0.0.1:6910 .local-check/haulback-art/replay
```
