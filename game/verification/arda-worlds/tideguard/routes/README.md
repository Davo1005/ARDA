# Tideguard · Spindle Quay

Both team replays preserved all 1,360 [Sailcloth lines](../../sailcloth/routes/rays.json.gz). A static triangle now intersects each of the 1,248 blocked torso segments before the target cylinder. All 112 free segments stay clear.

| First matching block | Previously unmarked stops now covered | Included actual room shots |
|---|---:|---:|
| West quay rail 71 | 128 | 6 |
| Other quay bays 72–76 | 596 | 0 |
| Market entry 79 | 296 | 8 |
| Lane window 64 | 2 | 2 |
| Total | 1,022 | 16 |

Shared edges count once at the lower index. The 72 original two-player room tests produced 24 hits and 48 stops. The player centres, aim, damage and sight decisions are identical. Static intersection is a geometry test. It cannot establish the on-screen size or recognisability of a rival.

## Access and geometry

The [Sailcloth navigation tests](../../sailcloth/routes/README.md) ran independently against both published binaries. Their four native ledgers match in full after lifting revision and server IDs into `comparison.json`. This covers 7,120 samples on both ramps and returns, both teams and stances, 224 door round trips, 256 spawn protection tests, 512 local steering legs and two 35-leg patrols. The 32 separate bot approaches also match. The east building still records 29 wall touches. Every visitor arrives on one plan.

`geometry.json.gz` follows the original shot order. The guard and gauge vertices fit the existing rail and wall footprints. The old handrail, turn and 40 direct patch bearings retain their original geometry and contacts. The server treats these legacy blocks as barriers across their full XZ footprint and limits reported impact height to each block's top. Some guard panels rise higher to meet the actual oblique line. Both double and Float32 vertex tests agree across the original 1,360.

## One-millimetre checks

`extra.json.gz` records runs and selected exact segments. A run gives the track, native block indices, and a bit mask for the new meshes. Bit 1 means a strict double intersection and bit 2 means a packed Float32 intersection. Millimetres start at Z −24 on the west and east runs, and at X −14.2 heading west on the market ramp. The market return must reach Z −7.92. A 1 mm inset missed both directions across four stance pairs each at X −15.396 and −15.397. The final lip closes all 16.

Of 122,824 exact grid probes, 120,456 stop and 2,368 are open. The packed test covers every stop. The strict double test records 120,448 unique crossings. Eight segments lie in the west end face at Z −18. An independent test intersects them with the centre X of that rectangle and verifies at least 110 mm vertical clearance to its edges. Four first meet the original doorway blocks there. Separately, 216 accepted room shots cover three pairs of positions, both directions, four stance combinations and nine model pairs. All stop and meet static geometry.

The old dark post ends crossed 200 open grid probes, all crouched in both directions, Z −24.050 through −24.001. Faces 56, 57, 128 and 129 were responsible. The forward 16 post and cap vertices now stop at Z −24. Eight rear coordinates differ by one double rounding step with identical Float32 values. Reverting those components reconstructs the original mesh digest. No open grid probe hits any static triangle. A separate extrapolation of the 800 foot probes through all nine model-height pairings also clears the original post area.

## Repeat

From the repository root with Python 3, .NET 10, and Node 24, use both unpacked publications. The final command works with archived files alone and checks the native hashes and compressed results.

```powershell
python -B game/qa/tideguard_routes.py before .local-check/sailcloth-live
python -B game/qa/tideguard_routes.py after .local-check/tideguard-trim
python -B game/qa/tideguard_routes.py seal .local-check/tideguard-routes/verified
python -B game/qa/tideguard_routes.py verify game/verification/arda-worlds/tideguard/routes
```
