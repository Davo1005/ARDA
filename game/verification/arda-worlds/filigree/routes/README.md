# Cerulean Lift · South upright

[Comparison](comparison.json) · [Width trials](gauges.json) · [Room replay](post.json.gz) · [Mesh intersections](precision.json.gz) · [Driver](../../../../qa/filigree_routes.py)

The blue upright marks **44 additional blocked torso lines**. All 44 already stopped damage in Spoke. Both teams still have the same clear shots. The upright sits inside the existing lamp collision box, block 78.

## Width and precision

Keep the centre at (6.387, 1.891, −20.31), the height at 168 mm and the depth at 6 mm. Vary only the width. Each trial clips finite torso segments in both directions against the proposed box, then repeats with Float32 coordinates. The endpoints retain the original native precision. The table gives the minimum distance to an edge of the entry face after packing.

| Width, mm | New lines | Lamp first both ways | From Cyan, mm | From Amber, mm |
|---:|---:|---:|---:|---:|
| 6 | 42 | 38 | 0.468 | 0.762 |
| 8 | 44 | 40 | 0.651 | 1.762 |
| 10 | 44 | 40 | 1.651 | 0.174 |
| 12 | 44 | 40 | 2.651 | 1.174 |
| **14** | **44** | **40** | **3.651** | **2.174** |
| 16 | 46 | 42 | 0.00145 | 0.00762 |
| 18 | 48 | 44 | 0.292 | 0.745 |
| 20 | 48 | 44 | 1.292 | 0.734 |

The selected **14 mm** width has the largest minimum margin across both directions. C5/A8 at tick 211 sets the limit. At 16 mm the two new C7/A1 crossings at 122 barely touch a corner. At 18 and 20 mm the added C5/A8 crossings at 210 leave less than 1 mm in at least one direction.

Only the 14 mm mesh is published. The triangle check on that mesh agrees with all 44 predicted lines, both ways, in source and packed coordinates. All 298 prior faces retain their vertices, materials and placement. All 320 crossings on the three earlier ties retain the same entry points. No previous contact moves to the upright.

## Shots and visibility

All 118,043 paired sight lines were tested from both ends. None of the 94,668 clear lines hit the lamp. Of the 2,376 [segments crossing the glass enclosure](lines.json.gz), 1,218 now touch the frame or shaft, up from 1,174. Another 1,158 still cross the collision box without touching either model.

Both mark assignments reproduce the following contacts. The lamp is the first blocker from Cyan in all cases. In four reverse casts another obstacle comes first, so 40 of the 44 lines reach the lamp first from both sides.

| Pair | Ticks | Lines over both assignments | First block from Amber |
|---|---|---:|---:|
| C5/A6 | 194 | 2 | 78 |
| C5/A7 | 236 | 2 | 78 |
| C5/A8 | 199, 211–226 | 34 | 78 |
| C7/A2 | 126 | 2 | 91 |
| C7/A5 | 123 | 2 | 78 |
| C8/A7 | 37 | 2 | 91 |

The new replay follows seven pairings through the entire block crossing, plus two ticks on either side. Each of the 302 samples fires from both sides in a duel and an occupied room. All 176 shots at the 44 marked contacts miss. The 152 hits across 38 nearby samples still land, including C5/A8 at 188–189 and 236–237.

| Evidence per build | Attempts | Recorded damage |
|---|---:|---:|
| [Original rooms and single-seat omissions](../../wickglass/native/) | 7,808 | 3,456 |
| [Earlier controls](../../bluewire/routes/direct.json.gz) | 848 | 88 |
| [Lower tie controls](../../northreed/routes/supplement.json.gz) | 1,048 | 72 |
| [South upright](post.json.gz) | 1,208 | 152 |
| **Total** | **10,912** | **3,768** |

Every damaging segment stops at the first selected player's cylinder. This includes the A3 interceptions of C8/A6 fire at 28 and 36–38. None of those 3,768 segments enters the glass collision box or intersects any trial width. All recorded shots and recipients match between the two builds.

## Routes and replay

Both publications reproduce 27,519 positions across 128 races, 200 routes, 28 room visits, 16 crossings, 24 sight checks and two 13-leg patrols. Standing and crouching approaches retain 352 guide steps, 32 returns and eight delivery circuits with 84 stops and 16 stair runs. The delivery runs return within 2 mm and need no replans or wall corrections.

Offline verification reads the checked-in records, including the [previous lamp mesh](../../bluewake/routes/), and requires Python 3.10 or later. Run the following command at the repository root.

```powershell
python -B game/qa/filigree_routes.py verify
```

For a new recording use Node 22 or later and the .NET 10 SDK. Point the driver to separate published builds. The last command verifies a fresh copy under the scratch directory.

```powershell
$q = 'game/qa/filigree_routes.py'
python -B $q before .local-check/spoke-live
python -B $q after .local-check/filigree-live
python -B $q seal .local-check/filigree-routes/replay
```
