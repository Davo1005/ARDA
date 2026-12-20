# Bluewake · Cerulean Lift

The lower south tie marks **46 additional blocked lines** at the lamp. The game still allows the same shots. The two earlier ties and the original 292 faces are unchanged. Both teams follow the same routes.

## Why 12 mm

This [comparison](gauges.json) keeps width 408 mm, depth 6 mm and centre (6.55, 1.212, −20.31) fixed. The alternatives use isolated slab intersections with the original full-precision paths. Only 12 mm is in the published build. For that build we also tested the actual triangles, before and after packing vertices to Float32, in both directions.

| Height (mm) | New contacts | Already marked | Minimum packed margin from cyan / amber (mm) |
| ---: | ---: | ---: | ---: |
| 5 | 44 | 84 | 0.500 / 0.500 |
| 6 | 44 | 86 | 1.000 / 1.000 |
| 8 | 44 | 86 | 2.000 / 2.000 |
| 10 | 46 | 88 | 0.076 / 0.066 |
| **12** | **46** | **88** | **1.076 / 1.066** |
| 14 | 46 | 88 | 2.076 / 2.066 |

Margin means distance to the nearest edge of the entry face. The 10 mm version just catches C6/A8 at tick 395 on both mark assignments. At 12 mm the same crossing has over 1 mm to spare. The [entry points](precision.json.gz) include all three ties. Player visibility is measured separately.

## Native replay

Each edition ran 128 paired approaches. Of 118,043 torso segments tested both ways, 94,668 were clear on the server. None hit the lamp art. Of 2,376 segments that cross block 78, the shaft or frame now touches 1,174, up from 1,128. The remaining 1,202 have no such intersection. A visual mark indicates existing cover. It does not prevent damage.

The [supplement](../../northreed/routes/supplement.json.gz) covers 262 samples. All 44 original cases and both extra crossings at tick 395 strike the lamp first in both directions. Neither shooter deals damage there, in duels or occupied rooms. The same 72 nearby hits land across 18 samples, with both shooters and both room types. Across the 7,808 original shots, 848 [earlier controls](../../bluewire/routes/direct.json.gz) and 1,048 supplemental shots, all 3,616 successful lines reach their actual recipient without intersecting the new tie. This includes A3 intercepting the C8/A6 shot at 28 and 36–38.

Both editions reproduce 27,519 positions, 200 routes, 28 room visits, 16 crossings, 24 sight checks and both 13-leg bot patrols. Standing and crouched approaches on both teams retain 352 guide steps, 32 returns, eight delivery circuits and 16 stair runs. Neither tram approach requires a replan or produces a wall contact.

## Follow-up

A short vertical member between the south rails is worth testing at x 6.387, y 1.891, z −20.31. Clipping the [remaining lines](lines.json.gz) to x 6.383–6.391, y 1.807–1.975 and z −20.313 to −20.307 identifies 44 more contacts. C5/A8 accounts for 34, at 199 and 211–226 on both assignments. This is a geometric estimate only. Replay those shots and check moving silhouettes before adding anything.

## Repeat

Use Python 3, Node 22 or newer, .NET 10 and the separate publications from the repository root. The verifier works offline. It checks [recorded hashes](comparison.json) against the [Wickglass](../../wickglass/native/), [Fanlight](../../fanlight/routes/), [Bluewire](../../bluewire/routes/) and [Northreed](../../northreed/routes/) records with the corresponding revision and server identity.

```powershell
$q = "game/qa/bluewake_routes.py"
python -B $q before .local-check/keelturn-live
python -B $q after .local-check/bluewake-live
python -B $q seal .local-check/bluewake-routes/replay
python -B $q verify game/verification/arda-worlds/bluewake/routes
```
