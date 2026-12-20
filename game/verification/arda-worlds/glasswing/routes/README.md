# Cerulean Lift · The second south upright

[Results](comparison.json) · [Room samples](glass.json.gz) · [Native lines](lines.json.gz) · [Width study](gauges.json) · [Triangle tests](precision.json.gz)

The second south upright adds a visible marker to **eight existing blocked lines**. All eight already stopped shots against the lamp enclosure on Keelson. Glasswing marks 1,226 of 2,376 torso crossings with the shaft or frame. The remaining 1,150 still pass through gaps in the artwork. Both builds keep the same 94,668 clear lines.

## What changes

The new piece sits in block 78 at (6.713, 1.891, −20.31) m. It measures 16 mm across, 168 mm high and 6 mm deep. It adds six faces and twelve triangles, leaving the first 304 faces, their vertices and the instance transform untouched. The earlier ties and upright keep all 364 recorded intersections.

Each row represents two mark assignments. The two blocker columns give the first solid block traced by the server from each end.

| Players | Step | From Cyan | From Amber | Effect |
|---|---:|---:|---:|---|
| Cyan 5 / Amber 6 | 232 | 78 | 78 | Newly marked |
| Cyan 5 / Amber 7 | 240 | 78 | 78 | Newly marked |
| Cyan 7 / Amber 2 | 130 | 78 | 78 | Newly marked |
| Cyan 7 / Amber 5 | 127 | 78 | 78 | Newly marked |
| Cyan 8 / Amber 7 | 41 | 78 | 91 | Already marked |

For Cyan 8 / Amber 7 at step 41, the Cyan approach reaches new face 304 before old face 72. The shot still stops on the same block. This accounts for two changed frame contacts without adding to the eight newly marked lines.

### Two views of the glass

On Cyan 7 / Amber 2, steps 123–130 still stop damage in both directions. At step 126 the first south upright marks the crossing, with block 91 closer from Amber. At 130 both directions reach the lamp first. The new upright marks that crossing. Steps 131 and 132 still hit in both room types and from both sides.

The Cyan 6 / Amber 1 comparison covers steps 329–349. These 42 lines across two assignments still reach block 78 first from either end. They remain unmarked by the shaft and frame. The [alternative north uprights](gauges.json) touch 16 or 18 of those lines. They are absent from the release.

## Precision

The checker tests finite segments against the published triangles in both directions, keeping native endpoints while comparing original and Float32 vertex positions. It separately intersects the new box and verifies the entry point on each face. The table gives the closest distance to the edge of a packed entry face, including overlap with earlier work.

| South width, mm | Newly marked | Already marked | Cyan minimum, mm | Amber minimum, mm |
|---:|---:|---:|---:|---:|
| 8 | 2 | 0 | 1.281 | 0.185 |
| 10 | 4 | 2 | 0.201 | 0.468 |
| 12 | 8 | 2 | 0.284 | 0.081 |
| 14 | 8 | 2 | 1.284 | 0.840 |
| **16** | **8** | **2** | **0.460** | **1.841** |
| 18 | 10 | 2 | 0.698 | 0.904 |
| 20 | 10 | 2 | 1.698 | 0.876 |
| 22 | 10 | 2 | 2.698 | 1.876 |
| 24 | 12 | 2 | 0.228 | 1.241 |

Only the 16 mm candidate is in the published mesh. Its narrowest packed margins occur on Cyan 5 / Amber 6 at 232 and Cyan 7 / Amber 5 at 127. The 18 mm option also marks Cyan 7 / Amber 4 at 131, where block 91 comes first from Amber. These measurements describe where a line crosses the geometry. Visibility on screen also depends on the camera, renderer and resolution.

## Room checks and routes

The server replay covers all 2,376 crossings plus 134 nearby states. For each state, both players fire in a duel and an occupied room. All 9,504 attempts on the crossings miss. The remaining 536 attempts produce 324 hits, each on the intended opponent. The [earlier first-block record](../../keelson/glass.json) matches every centre cast. The lamp is first in both directions on 2,230 crossings. Block 91 is first from Amber on the other 146.

The [older room checks](../../filigree/routes/README.md) also reproduce all 10,912 attempts and 3,768 damage recipients. Those include 152 successful shots from the earlier upright and 72 from the lower tie. The checker traces the actual recipient of each hit, including bystanders, to the near edge of the body cylinder. All 4,092 recorded damage segments across both suites clear the model. The suites repeat some of the same states.

Both builds reproduce 27,519 recorded positions in 128 races across 64 seat pairings. The 200 routes, 28 room visits, 16 crossings, 24 sight checks, two 13-leg patrols, 352 guide visits and 32 returns agree. Eight delivery circuits cover 84 stops and 16 stair runs, with a maximum return error under 2 mm.

## Reproduce

[Python driver](../../../../qa/glasswing_routes.py) · [Triangle checks](../../../../qa/glasswing_routes.mjs)

From the repository root, Python 3.10 or later can verify the archived comparisons offline.

```text
python -B -X utf8 game/qa/glasswing_routes.py verify
```

A fresh recording needs Node 22 or later, the .NET 10 SDK and two Release publications with their web assets.

```text
python -B -X utf8 game/qa/glasswing_routes.py before .local-check/keelson-live
python -B -X utf8 game/qa/glasswing_routes.py after .local-check/glasswing-live
python -B -X utf8 game/qa/glasswing_routes.py seal .local-check/glasswing-routes/replay
python -B -X utf8 game/qa/glasswing_routes.py verify .local-check/glasswing-routes/replay
```
