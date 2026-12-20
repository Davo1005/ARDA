# Spindle Quay · Market windbreak

The market panel is **55 mm shorter**. Its lower edge still starts at 740 mm and rises one metre for every three metres along the ramp. The two quay runs, window gauge and loft remain unchanged. The [published geometry](geometry.json.gz) matches the isolated 695 mm panel down to the individual faces and vertices.

[Comparison](comparison.json) · [Height trials](sweep.json) · [Grid and live shots](extra.json.gz) · [Native driver](../../../../qa/starboard_routes.py)

## Choosing the upper edge

The two tallest standing runners set the limit. At the folded return plane, their shot crosses 691.517 mm above the sloping base, 0.640 m along the panel. At the sheet 1 mm farther inside, the shot crosses 691.702 mm above the base. The new sheet extends **3.298 mm** beyond that line. Reversing the roles gives the same coordinates.

Each trial used the published panel builder with just the market dimensions replaced in memory. The table counts previously blocked lines that miss the trial panel. The first two columns of misses use the fine grid and the original 1,360 controls. The last counts misses among the 216 additional live room shots. Source and Float32 vertices agree. No trial covers an open line.

| Height above 740 mm base | Grid misses | Original control misses | Additional room misses |
|---|---:|---:|---:|
| 600, 620, 640, 650, 651 mm | 7,010 | 74 | 18 |
| 652, 660 mm | 0 | 0 | 16 |
| 680 mm | 0 | 0 | 8 |
| 690, 691 mm | 0 | 0 | 2 |
| 692, 693, 694, **695**, 700, 720, 740, 750 mm | 0 | 0 | 0 |

The first passing whole millimetre is 692. The selected panel leaves another 3 mm. Separate trials held the top at 1,440 mm while raising the base from 800 to 980 mm. Those retained the sampled cover. At 980 mm the painted sail protruded 10.8 mm above the sheet.

## Shots and sight

* The 1 mm grid contains 122,824 segments across the market and two quay runs. The guard or gauge meets **120,456 stops** after packing. The strict double test reports 120,448. The remaining eight lie on the unchanged west end face at Z −18. An independent in-face check confirms at least 110 mm to its vertical edges. All **2,368 openings** remain clear. The market boundary stays between X −15.395 and −15.396 for all four stance pairs and both directions.
* The 1,360 [original lines](../../sailcloth/routes/rays.json.gz) keep 1,248 stops and 112 openings. The recorded first mesh intersection changes on 257 market lines. Every server decision stays the same. The 72 original room shots still deliver 24 hits and 48 stops. Another 216 accepted room shots across three positions and nine model pairings still stop. The packed scene check covers these additional shots, the original lines and all open grid segments.
* The [market sweep](sweep.json) also adjusts torso heights for all nine model pairs on 29,608 market grid segments. Both builds keep all 266,472 classifications in both precisions. This is a geometric extrapolation. The live shots above provide the room measurements.
* The [Tideguard archive](../../tideguard/routes/README.md) supplies the unchanged grid controls and west end check. Its historical `priorOnOpen` field refers to 200 overhang intersections in the earlier Sailcloth build. Filigree and Starboard each record zero.

## Access

Both builds reproduce the [Sailcloth](../../sailcloth/routes/README.md) walk, return and shot records, with only the publication identities lifted into the comparison. The checks include 7,120 movement samples, eight team and stance walks, 224 door returns, 256 spawn protection checks, 512 short bot legs, two 35-leg patrols and 40 views of the stitched patch.

The [32 current bot visits](east.json.gz) match between Filigree and Starboard. Every visitor arrives on one plan without touching a wall. The older Tideguard report recorded 29 wall contacts in the east. The current baseline already incorporates the later steering fix.

## Repeat

Python 3.10 or later can verify the archive offline from the repository root.

```powershell
python -B game/qa/starboard_routes.py verify
```

To record fresh results, use Node 24, the .NET 10 SDK and the two published builds. The last command verifies a separate copy in the scratch directory.

```powershell
$q = 'game/qa/starboard_routes.py'
python -B $q before .local-check/filigree-sealed
python -B $q after .local-check/starboard-live
python -B $q seal .local-check/starboard-routes/replay
```
