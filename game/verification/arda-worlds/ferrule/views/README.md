# Ferrule · comparing the repair aisle

[Open the paired viewer](../index.html). Use the first six views to switch between opposite outcomes at a fixed position. The two inputs mark lateral offsets at the target range. Changing from 108 to 162 mm changes the heading. The actors stay put. Select a scene from the other eight thumbnails to see the workshop without actors.

| View | 108 mm | 162 mm |
| --- | --- | --- |
| Stand from the south | [Blocked](after/rim-s-1x.webp) | [Clear](after/rim-open-s-1x.webp) |
| Workbench | [Clear](after/lip-open-s-1x.webp) | [Blocked](after/lip-s-1x.webp) |
| Stand from the north | [Clear](after/back-open-s-1x.webp) | [Blocked](after/back-s-1x.webp) |

All three pairs use offsets 10 and 11 of the native replay, in order, for both actors standing or both crouched. The bench shot at 162 mm already had visible backing when crouched. The standing shot crossed an apparent opening. The comparison keeps the two stances distinct.

The ring is an analysis overlay. The [viewer check](../../../../qa/ferrule_viewer.py) uses the recorded entry point into the collision box or computes the near intersection with the 0.45 m player cylinder. The projected point is 8 cm below eye height because both actors share a stance. A ring over an older image marks the same contact at which the visible surface used to be missing. The photos themselves are unmarked, lossless captures. The small crops display the same source files.

[The manifest](visibility.json) records all poses, hashes and pixel changes. The [capture script](../../../../qa/ferrule_views.py) uses a fixed 640 × 360 viewport. Each view includes standing and crouched WebGL at 1× and 2×, plus standing 1× and crouched 2× Canvas. The first eight unoccupied cameras reuse the [Spokeguard reference](../../spokeguard/views/visibility.json). Every baseline image for those views matches the earlier capture. The exit views remained identical. The additional mesh adds 436 triangles in 200 faces. Removing just this mesh from the test's prepared stream restores all 47,600 pre-existing triangles.
