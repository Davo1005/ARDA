# Opal Viaduct · reading the twin strips

Open the [comparison](../index.html) locally. The first tab has five viewpoints at six rendering settings. Move the divider across the upper and lower edges of the sign. The third tab magnifies native pixels from the turn series. AB and BA exchange the assignments. Pick AB A8 42 on WebGL 360 and move from the centre to either end.

| 360 × 204 | A8 before | A8 after | C8 before | C8 after |
|---|---:|---:|---:|---:|
| WebGL, smoothing off | 24 | 50 | 90 | 102 |
| WebGL, smoothing on | 14 | 40 | 86 | 102 |
| Canvas | 58 | 66 | 102 | 102 |

Each column counts passes out of 102 per renderer. The cameras look along the original approaches at ticks 42–44. Each assignment has 17 equally spaced horizontal offsets in projected pixels, from −½ to +½. The two illuminated strips must be at least 32 luma units brighter than the central column on the same row. The [original sampler](../../../../qa/kitewire_marks.py) uses positions 117 mm left and right of centre, 65–172 mm above or below the middle. That leaves both holes out of the contrast test.

The unmodified Sealwake game gave 374 passes. The [straight 124 mm divider](../../sealwake/post/README.md) gained 80 and lost four. The tapered version has 462 passes. All 374 previous passes survive, including both ends of the tick 42 A8 turn for both assignments. The 88 gains are measured against Sealwake. All 150 remaining misses come from A8 at about 37 m. At 2.85 projected pixels the warm colour can remain visible even when the two strips merge. A split does not guarantee that a player can count both holes.

Across six settings the 18 fixed cameras include 36 A8 aim samples and 36 C8 aim samples. A8 improved from 26 to 36 passes. C8 held at 36. Hole pixel counts are unchanged throughout. None of the 12 fixed A8 WebGL phone-size samples shows two complete hole readings. A physical phone test is still open.

## How to check the print

The [geometry check](../../../../qa/twinfoil_shape.py) reads the assembled faces from both publications. Each 412 × 385 mm print sits on one plane. The divider stays 78 mm wide through the two holes, widens over 54.5 mm on either shoulder and reaches 124 mm under the pale tips. Each face has two 16-sided holes of radius 59 mm. Winding, convexity, non-overlap and total area are checked. The 327 faces outside both prints match in order. The single-hole stamps and the blank reverse of post 29 stay intact.

[Measurements](comparison.json) include the 66 PNG checksums. The [raw record](frames.json.gz) retains both meshes, samples, renderer names and camera order. Each strip is 17 columns of 17 × 13 pixel crops by 12 camera rows. The viewer enlarges them without smoothing. Its [browser test](../../../../qa/twinfoil_viewer.py) checks the coordinates from disk and compares all 1,224 crops pixel by pixel using a single local test origin.
