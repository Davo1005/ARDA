# Kilnmark · the bowl the machine rejected

Open the [Armenian comparison](index.html) from a local checkout. Drag the slider or use the two buttons. Each of seven stops offers standing and crouched views, both zoom levels and WebGL or Canvas. No server is needed for the gallery. To walk the route, start the [local game](http://127.0.0.1:5081/?world=seoul) and choose **Skip trailer → Explore world → Kiln walk**.

![A potter repairs the bowl that failed inspection](views/after/webgl/story-close.webp)

## Glaze Circuit

The [drying rack](views/after/webgl/corner.webp) now points left into the studio. On the [shelf](views/after/webgl/tiles-close.webp), three glaze samples separate the blue diamond, gold repair and paired leaves. Look back from the [courtyard](views/after/webgl/yard.webp) to see how the potter saved the rejected bowl. The work belongs to the existing repair story. It adds no interaction or sound.

The [camera record](views/comparison.json) includes 33 poses with two renderers from each build. The first eight WebGL images match the [survey](../fifthnote/glaze/cameras.json). The paper hall and inside of the rack stay unchanged. The 1× standing shelf edit fits inside pixels 382–450 by 152–176 in WebGL. All 60,207 original triangles remain in the same sequence. Three decorative meshes add 154 faces and 446 triangles. Close 2× framing can crop the bowl on the rack or the border of the mural. Use the lane or centre position to see each whole panel.

## What stayed playable

- [Movement and progression](routes/README.md) cover the 42.793 m walk with both teams, both stances and both directions. All 416 assigned bot legs finished on their first plan without a wall touch. The separate crouched north-east turn still retries once per team. Both collection orders and the repair, planting and replay passed on desktop and emulated touch.
- [All 24 worlds](checks/README.md) retained their starts, cover, 3,072 races, 2,368 fixed visits, 384 pursuits, 22 walks and story exits. The 600 studio and 792 workshop comparisons plus 2,042 equipment and first-contact samples matched. Previously recorded contacts on other paths remain. The first interception still hits an invisible A2 at tick 29 on both assignments. The next sampled pose shows one pixel. See the [raw checks](checks/regression.json) for the occupied and omitted-player controls.
- [Live checks](live.json) replayed the four studio and three rehearsal stops on keyboard and portrait touch emulation after switching both local ports. The [release record](release.json) covers 1,216 packaged files and 1,124 served files per port. Only the two scene revisions changed. All 144 [atlas photos](atlas.json) retain their original bytes. Ambient audio and footsteps start off and respect saved choices.

## Timing

The [gate study](gate/README.md) describes the change to the order of three backing layers in Resonance. All 64 reference images matched. The gate median moved from 6.7 to 6.4 ms. The return median stayed at 7.3 ms.

The [Glaze Circuit replay](timing/seoul.json) held at a 5.3 ms median and 8.5 ms p95 over 2,304 draws per edition. The rows show 576 frames per edition at each camera. The last column compares six-frame blocks in the same conditions.

| Camera | Median ms, before → after | p95 ms, before → after | Median paired change, ms |
|---|---:|---:|---:|
| Hall corner | 5.2 → 5.3 | 8.6 → 8.6 | +0.050 |
| Shelf | 5.3 → 5.4 | 7.9 → 7.9 | +0.050 |
| Mural | 5.25 → 5.2 | 8.0 → 7.7 | −0.150 |
| Yard | 5.5 → 5.4 | 9.3 → 9.2 | +0.025 |

These are synchronous 800 × 450 render times on local Chrome with three detail levels, 1× standing and 2× crouched, alternating draw order and reversing page creation order. They exclude full match costs. Physical phone performance remains unmeasured.

## Repeat

Use Python with Playwright, Chrome and Pillow. Run from the repository root. Supply separate isolated endpoints for the preceding commit in [release.json](release.json) and this release. The first URL below must serve Fifthnote. Both normal player ports now serve Kilnmark.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7102'
$out = '.local-check/kilnmark-review'
python -B game/qa/kilnmark_views.py $before $after $out
python -B game/qa/kilnmark_gate.py $before "$out/gate-profile.json"
python -B game/qa/kilnmark_cost.py $before $after "$out/timing"
python -B game/qa/kilnmark_viewer.py --screens "$out/gallery"
```

The gallery check verifies all 132 saved images and opens every option at 320 and 1,220 pixels. For the next map, start from the [Rime Ferry survey and turn test](ferry/README.md).
