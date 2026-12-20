# Ferrule verification

[regression.json](regression.json) compares Spokeguard `66ab7662371c` with Ferrule `eca8884b2b49`. The only changed world revision is Frostwheel. This test separates a server hit, geometry crossing the line to the rival, and the amount of the rival visible from eye height.

## From 200 centre shots to 21,800 directions

The [Goldspoke pairs](../../../../qa/goldspoke_checks_masks.py) give 14 stand positions and 11 bench positions. In a 16-seat room C1 and A1 face one another in both shooting directions with four posture combinations. Each arrangement gets 109 aims. The server resets health, equipment and timing between shots while preserving positions. Only the shooter turns for each aim.

| Native result and static trace | Spokeguard | Ferrule |
| --- | ---: | ---: |
| Hit with a clear line to the target cylinder | 12,892 | 12,892 |
| No recipient, furniture crossing and visible geometry | 7,807 | 8,808 |
| No recipient, furniture crossing with a visual opening | 1,001 | 0 |
| No recipient, exact tangency and no furniture crossing | 100 | 100 |

The new geometry covers all 777 former stand openings and 224 bench openings. All 7,807 previously covered lines retained some visible backing. All 128 centre hits remained clear and all 72 stopped centres retained their backing. No shot changed recipient.

At exact ±450 mm, floating-point target acceptance matters. The last 100 misses comprise 72 at −450 mm and 28 at +450 mm. A further 172 misses at tangency also cross furniture. The table classifies the observed recipient and geometric overlap separately. It does not infer which test rejected an exactly tangent shot.

### Reading the angles

[windows.json](windows.json) records sampled angle ranges in radians relative to the central yaw. The table is ordered by angle. Aim indices interleave, so use the explicit count. The endpoints are measured samples and do not imply continuous coverage between them. For horizontal separation D, indices 0–16 use atan2(offset, D) for offsets −432 to +432 mm in steps of 54 mm. Indices 17–106 use asin(offset / D) at −450 to +450 mm in 10 mm steps, omitting zero. The last two use −449.99 and +449.99 mm respectively.

[angles.json](angles.json) lists the 1,001 repaired lines (kind `gap`), 296 outermost hits (kind `hit`) and seven additional gallery controls. A key such as `stand/3/a/SS/10` denotes pair 3, aiming at A1, shooter standing, rival standing, aim 10. The central direction is atan2(Δx, Δz). `yaw` is the actual direction and `offsetRad` is its signed turn. Coordinates are [x, y, z] in metres. The `aim` point lies at the projected distance to the rival. The `wall` field marks native cover entry and `mesh.d` is horizontal travel to the first visible triangle. A triangle must fall before the target's near cylinder edge. A decorative surface may be inset from the collision plane.

## What the player sees

[angle-views.json](angle-views.json) records 439 paired occupied views at 360 × 204. The 148 arrangements with hits each had one uninterrupted run of accepted samples. We tested the two outermost accepted samples of each run, covering the nearest direct hit to every repaired angle where an accepted shot existed. We also tested both extremes of the prior gaps, then added gallery shots to reach 302 accepted and 137 stopped directions in total. These images sample the geometric sweep.

- Every target remained visible. In 117 of the 296 outermost accepted shots at least one count dropped. At `bench/4/c/CS/106` the rival fell from 1,250 to 707 WebGL pixels with smoothing off. Across the 302 legal directions the smallest remaining body contributed 151 WebGL pixels, 240 with smoothing and 135 software depth samples.
- The first three counts use equipped rivals, then the same three measurements repeat without handheld faces. The browser override keeps vertex positions, arm pose, vest and other players. WebGL counts visible target pixels without boot shadows at high detail, smoothing off then on. Canvas counts extra depth samples over the other players and environment, including focus rays. Both use desktop Chrome. These results do not measure a physical phone.
- [centres.json](centres.json) repeats all 200 centre views using [Spokeguard's controls](../../spokeguard/checks/README.md). Counts changed in 41 clear and 40 blocked views. Every previously visible rival remained visible. The strongest change occurred behind the bench at `bench/5/c/CS`, a blocked shot where the equipped WebGL silhouette fell from 1,403 to 110 pixels.

## Retained controls

Across 472 paired configurations, 240 of 2,832 WebGL masks and 77 of 944 Canvas masks changed, all at the stand and bench. The floor, rear doors, yard, arrows, studio, moving views and occupied crossfire checks matched. The 21,800 workshop shots are a subset of 84,584 local shots. All local outcomes and 167,424 spawn checks match the previous release. Frostwheel and Coalclay each retained 92,160 moving sight samples.

Across 24 worlds the paired suite checks both teams, 384 starts, 150 cover positions, 2,368 bot visits, 3,072 opening races, 31 live rooms per build, 22 walks, 286 directed paths and 24 story returns. It compares station views, actor masks, 144 plate files and renderer controls. Audio checks include silent ambience and footsteps on first launch, saved preferences and navigation away from play.

## Replay

Use .NET 10, Node supporting ES modules, Python with Playwright and the repository QA packages, and Chrome. From the repository root, serve the two published builds from isolated databases. Defaults are `.local-check/spokeguard-tools` at loopback 5081 and `.local-check/ferrule-rack` at 7052.

```powershell
./game/qa/ferrule_checks.ps1
```

Override `-Before`, `-After`, `-Old` and `-New` for alternate paths and URLs. The default output is `.local-check/ferrule-checks/verified`. Use the same browser and graphics driver to reproduce the archived baseline masks. With raw ledgers already present, rerun only the angle or view comparison using the following commands.

```powershell
$w = '.local-check/ferrule-checks'
python -B -X utf8 game/qa/ferrule_checks.py --angles $w "$w/verified"
python -B -X utf8 game/qa/ferrule_checks.py --views $w "$w/verified"
```
