# Spokeguard regression

The paired checks compare Goldspoke (`4ac931af245f`) and Spokeguard (`66ab7662371c`). Only Frostwheel changed revision. [regression.json](regression.json) records the builds, file hashes, room results, routes and masks. [workshop.json](workshop.json) lists every sampled centre line in both directions, with all four combinations of standing and crouching.

## The stand and bench

The 200 centre shots use 25 pairs of points from [the Goldspoke fixture](../../../../qa/goldspoke_checks_masks.py). C1 and A1 move into the tested positions. The other 14 players remain at their starts. A key such as `stand/8/a/SS` refers to stand pair 8 aimed at A1 with both players standing. The shooter posture comes first.

- **All 128 direct hits remain clear** to the target cylinder. Each target remains visible with equipment and in a second test that removes handheld items from the occupied room.
- **All 72 stopped shots now intersect visible workshop geometry** before reaching the target. The repair stand accounts for 30 newly backed lines and the bench for 12. The other 30 already intersected older objects. The new mesh is first on 53 lines, the original workshop on 14 and the cycle on five. Native collision points did not move.
- A `point` is the collision boundary in metres [x, y, z]. The first triangle distance `first.d` is measured along the ground projection of the shot. The test uses Wayfinder torso heights 1.25 m and 0.87 m. Art may sit behind the native contact. The test only establishes visible coverage somewhere between the two players.
- Each row lists paired readings in the order shown by `columns`. The first two use an isolated equipped rival at 480 × 270. The final three use a 360 × 204 occupied room with all hand attachments omitted in a browser response override, retaining vertices, stances, vests, arm poses and peer depth. WebGL counts pixels without boot shadows. The two smaller WebGL readings have smoothing off then on. Canvas counts changed depth samples including extra rays near the centre. All three WebGL detail settings agreed at each size and smoothing choice.
- Some silhouettes narrowed. Among direct hits, 24 equipped views and 22 occupied body views changed. The smallest remaining body at 360 × 204 gave 1,157 WebGL pixels, 1,454 with smoothing and 2,065 Canvas samples. At `bench/3/c/SC`, only 1 cm outside the cover edge, the Canvas body reading moved from 2,964 to 2,065. All 72 stopped shots also show at least part of the rival from eye height. The check does not equate a visible shoulder with a clear torso shot.

## Wider checks

Across 472 paired configurations, 288 of 2,832 WebGL masks and 95 of 944 Canvas masks changed. Every change is at the stand or bench. No visible rival disappeared. Moving controls at the three opening pairs, the arch, delivery yard, studio, return and 152 floor sites all matched. The 28 occupied crossfire controls also matched. Native recipients matched all 84,584 local shots at 109 aims per stance and direction. All 167,424 spawn shots still missed. The triangle coverage finding applies to the 200 centre shots only.

Both builds passed both teams' 384 starts, 150 cover positions, 2,368 bot visits, 3,072 opening races and 31 active rooms across 24 worlds. All 22 guided walks, 24 return checks, 286 directed paths, 144 plate files and both worlds' 92,160 moving sight samples apiece matched. Audio starts with ambience and footsteps off. The saved, independent and muted choices passed on both builds.

## Off-centre follow-up

The [wider angular sweep](angles.json) expands the triangle search bounds and repeats all 109 native aim offsets for each of the 200 centre fixtures. The two passes share 21,700 classified shots. We set aside 100 tangential misses at ±0.45 m with no prop intersection before the target cylinder. These are not counted as cover.

All 12,892 direct shots stayed free of mesh intersections. Of 8,808 blocked shots, 4,405 previously passed through visible gaps. The new pieces reduce that count to 1,001, comprising 777 at the repair rack and 224 at the bench. Every remaining gap also occurred before. The centre fix covers the 42 original centre cases. Oblique lines need further work. [Remaining keys and first wall coordinates](offsets.json.gz) are compressed JSON. The suffix after the stance is a zero-based index into the recorded offsets.

After running the paired checks below, use these commands to reproduce the sweep with local publication paths in $Before and $After.

```powershell
$w = '.local-check/spokeguard-checks'
node game/qa/goldspoke_checks_edges.mjs $Before "$w/pairs.json" "$w/before-damage.json" "$w/before-angle.json" --angles
node game/qa/goldspoke_checks_edges.mjs $After "$w/pairs.json" "$w/after-damage.json" "$w/after-angle.json" --angles
```

## Reproduce

Run from the repository root with .NET 10, Node supporting ES modules, Python with Playwright and the repository QA dependencies, and desktop Chrome. Small render targets were tested on desktop. No phone hardware was measured. The default source publications are `.local-check/goldspoke-loft` and `.local-check/spokeguard-tools`, served separately on loopback ports 5081 and 7042.

```powershell
./game/qa/spokeguard_checks.ps1
```

Use `-Before`, `-After`, `-Old` and `-New` for alternate publications and URLs. Results land under `.local-check/spokeguard-checks/verified`. The strict baseline compares against the [Goldspoke report](../../goldspoke/checks/regression.json), including its WebGL hashes. Use the same browser and graphics driver when reproducing exact masks.
