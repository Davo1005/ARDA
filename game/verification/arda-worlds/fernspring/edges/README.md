# Fernspring · The locker and shelf edges

**Keep Moonwake’s copper ties and gilt stitches.** The 1 mm recessed strip still leaves gaps and hides four previously visible C8 shots at Saffron Tideworks. Fine foil closes every sampled gap, but at normal magnification it often contributes no visible colour. No variant changed the game or its server.

For the next art pass, carry the existing seal around the corner with two contrasting painted bands 5–8 cm wide on the solid metal. Keep the existing face depth. Check the marks from the lane and repeat the C8 and movement comparisons before adopting them.

## Geometry and first visibility check

The [room and triangle replay](geometry.json) repeated 598 moving shots and 749 stationary shots on Moonwake. The moving poses and recipients matched Bookcloth. All five alternatives kept the 6,416 open segments clear, including all 126 damaging moving shots. None crossed any of the 609 damaging stationary lines, including the 34 C8 shots. The additional segments at 1 mm spacing between the original poses test geometry only.

| Addition to existing trim | Saffron gaps left | Cinder gaps left | Saffron masks changed / 92 | Cinder masks changed / 96 |
| --- | ---: | ---: | ---: | ---: |
| None | 374 | 36 | 0 | 0 |
| Continuous strip recessed 1 mm | 28 | 20 | 23 | 8 |
| Continuous strip flush | 0 | 0 | 21 | 0 |
| Longer ties, 2 mm high | 0 | 0 | 5 | 0 |
| Fine ties, 0.6 mm high | 0 | 0 | 5 | 0 |
| Foil, 0.3 mm high | 0 | 0 | 0 | 0 |

The flush strip hides A7 from C8 on aims 96–98. The recessed strip also hides aim 95. C8 stands and A7 crouches, with smoothing off. [Saffron controls](saffron-pilot.json) include C8 plus six moving edge poses at both timings. [Cinder controls](cinder-pilot.json) include 16 edge poses and the eight hits at aim 14 at both timings. Each runs both smoothing settings.

## Foil close-up

Foil extends the existing ties to the boundary with 0.15 mm depth. [Saffron](saffron-foil-colour.json) and [Cinder](cinder-foil-colour.json) matched all 4,050 Bookcloth readings at 360 × 204. The broader movement survey still found differences.

| WebGL movement survey | Poses screened | Rerendered | Alpha changed | Visible state changed |
| --- | ---: | ---: | ---: | ---: |
| [Saffron](saffron-motion.json) | 34,248 | 8,082 | 58 | 0 |
| [Cinder](cinder-motion.json) | 18,150 | 715 | 14 | 0 |

The screen projects all eight corners of each added box against the archived unobstructed player bounds with two extra pixels of margin. Chrome replayed potential overlaps, including near-plane ambiguity, at 640 × 360 and 360 × 204 with both 360 smoothing settings. Removing the foil restored every changed mask. One 640 view lost a whole pixel, from 1,402 to 1,401 at Saffron `drain/south/CS/back/32`. The remaining 71 differences affected partial coverage.

The actor-free lane views show these counts of pixels with any RGB change at 1×. The [Saffron](saffron-surface.json) and [Cinder](cinder-surface.json) files include the 2× angles. Cinder never exceeds one pixel, even at 2×. An RGB change alone cannot establish player recognition.

| Corner | 360 off | 360 smooth | 640 | 960 |
| --- | ---: | ---: | ---: | ---: |
| Saffron 19 | 1 | 7 | 3 | 8 |
| Saffron 20 | 0 | 0 | 1 | 3 |
| Cinder 19 | 0 | 0 | 0 | 0 |

## Reproduce

From the repository root use a Moonwake publication served on port 5081, .NET 10, Node, Chrome, Playwright and Pillow. The [runner](../../../../qa/fernspring_edges.py) adds [the test boxes](../../../../qa/fernspring_edges.mjs) only to local scene copies. The [original pose archive](../../bookcloth/README.md) supplies the signed controls.

```powershell
foreach ($test in 'native','pilot','colour','motion','surface') {
    python -B game/qa/fernspring_edges.py .local-check/moonwake-release .local-check/fernspring-edges .local-check/fernspring-edges/replay --job $test
    if ($LASTEXITCODE -ne 0) { throw $test }
}
```
