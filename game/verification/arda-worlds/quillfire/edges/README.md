# Quillfire · the missing third shaft

At Return crossing the third ivory shaft is on the **left** of the kiln badge. At 1× the old Canvas view loses it at all three detail settings and again on either side at ±2 mrad. The WebGL view keeps it. At 2× both paths already showed three shafts.

The cause is visible before the renderer tests for cover. In the 640×360 software buffer, the badge lies outside the extra central samples. Each of the eight horizontal scanlines through the old third shaft misses every pixel centre. The three original quads cover 3, 5 and 0 centres. With the new badge they cover 6, 9 and 9. The third now reaches one or two centres on every row. See `returnGrid` in [comparison.json](comparison.json) for the projected points and counts before depth testing.

### Observed output

Counts below are tagged output pixels in an 800×450 player view, in authoring order (screen right to left on the kiln).

| Camera | Pinwing Canvas | Quillfire Canvas | Pinwing WebGL | Quillfire WebGL |
|---|---|---|---|---|
| Return 1× | 9, 13, 0 | 20, 23, 27 | 13, 15, 14 | 26, 26, 25 |
| Return 2× | 36, 39, 29 | 83, 80, 85 | 41, 37, 36 | 83, 79, 80 |
| Cold kilns 1× | 17, 16, 19 | 42, 32, 36 | 16, 17, 18 | 32, 36, 34 |
| Cold kilns 2× | 59, 46, 63 | 97, 121, 123 | 40, 49, 46 | 107, 111, 110 |
| Feather kiln 1× | 20, 16, 16 | 36, 38, 36 | 14, 17, 13 | 30, 33, 30 |
| Feather kiln 2× | 49, 40, 55 | 103, 90, 109 | 46, 49, 42 | 97, 101, 102 |

Each build has 100 samples across two renderers. The four standing cameras use both lenses at High, plus yaw offsets of −4, −2, +2 and +4 mrad. Return and Cold kilns repeat at the two lower detail settings. Feather kiln repeats with the fire settled. Every revised kiln shaft gains pixels across all 80 kiln samples. The 20 jar controls retain the same shaft counts. All four saved jar pairs match in RGB. The three original return detail levels reproduce the [archived return counts](../../rekindle/art/return-shafts.json) at both lenses.

### Inspect or repeat

The 20 pairs in `before/` and `after/` are lossless regular Explore frames. The same filename in `pairs` gives SHA-256 over decoded RGB, three shaft counts and their individual bounds. Boxes use left/top inclusive and right/bottom exclusive pixel coordinates. The outer box and changed count cover the full scene, including other artwork. Additional quality and angle tests are in `measurements`.

The script uses the live tour cameras at 4,500 ms, checks support and standing clearance, then renders separate black and RGB diagnostic passes on the shaft faces only. Each channel increase above 38 counts as one output pixel for that shaft. The jar uses both sets of clipped die facets. Recolouring preserves the actual scene, depth and lens. Counts measure raster coverage. They do not test recognition or guarantee every screen size.

From the repository root, with Python, Pillow, Playwright and Chrome available, serve the two published builds locally and run the commands below. The second command also verifies the pairs. The last command repeats verification using the local capture records.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/quillfire_edges.py before --url http://127.0.0.1:5081
python -B game/qa/quillfire_edges.py after --url http://127.0.0.1:7200
python -B game/qa/quillfire_edges.py compare
```
