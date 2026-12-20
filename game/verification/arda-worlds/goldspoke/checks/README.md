# Goldspoke game checks

[regression.json](regression.json) compares Punchmark (Frostwheel revision `68cbf8333c45`) with Goldspoke (`4ac931af245f`). Only Frostwheel changed revision. The report binds the server assemblies, both renderers, layouts, all 144 plate files and served map revisions. This was a desktop Chrome run including the Canvas fallback and small buffers. No physical phone was used.

## Replay

From the repository root, serve both isolated publications with separate databases. The defaults expect Punchmark at `http://127.0.0.1:5081` from `.local-check/punchmark-print` and Goldspoke at `http://127.0.0.1:7032` from `.local-check/goldspoke-loft`. Use .NET 10, Node with ES modules, Chrome, Python with Playwright and repository QA dependencies.

```powershell
./game/qa/goldspoke_checks.ps1
```

Override `-Before`, `-After`, `-Old` and `-New` together for other directories and server addresses. The script recreates the shared Frostwheel arrival inputs and writes `.local-check/goldspoke-checks/verified/regression.json`. Compare matched builds on the same browser and graphics driver. Local server hashes can change on rebuild.

## Paired results

- Across 24 worlds the checks covered 384 starts, 150 cover pieces, 2,368 successful bot visits, 3,072 opening races and 31 active rooms per build. Visits, side results and legs match. The 286 directed paths matched for 196,788 frames. All 22 guided walks retained their 76 stops and 9,002 camera frames. All 24 return checks passed.
- Both versions start with background and footsteps off. Saved choices, independent steps, muting, navigation and a silent waiting room passed. The station comparison matched 144 static frames, 720 WebGL actor masks with corresponding unobstructed controls and 48 colour frames per renderer. Static checks covered 480 frames and 139,152 floor probes. All 48 lighting headings passed.
- Both Frostwheel and Coalclay retained all 92,160 native moving sight samples apiece. In Frostwheel, 97 local pairs cover the stand, bench, rear doors, yard, painted arrows and studio in both directions. There are 388 stationary configurations plus 84 moving ones from three opening pairs with both mark assignments. The latter use native feet and headings with gait sampled from 20 Hz updates. Both target postures were rendered. All 2,832 WebGL masks and their full silhouettes, 944 Canvas depth masks and 152 floor samples matched. WebGL counts alpha across three detail settings without boot shadows. Canvas counts changed depth samples including focus rays. Both include held equipment at 480 × 270.
- All 167,424 occupied spawn shots missed. For the 84,584 local shots the server moved C1 and A1 into checked positions, leaving the other 14 seats occupied. Four posture combinations and 109 aims yielded 56,376 intended hits, 25,520 misses and 2,688 interceptions along the yard arrows. The local table uses `*` for the intended rival, `.` for a miss and digits for other Amber seats. At centre aim, 524 hit the intended rival, 28 reached another and 224 missed. Of the misses, 152 still showed some of the rival in isolation. In all 28 interceptions both the intended rival and the actual recipient remained visible with peers present at 360 × 204 across three WebGL tiers and both smoothing settings.

## Existing workshop sight gap

The 200 centre shots at the repair stand and wheel bench agree with their native collision boxes in both builds. All 128 direct hits clear the static city triangles before reaching the target. Of 72 blocked shots, 30 meet visible geometry and **42 pass through open parts of the models**. This discrepancy predates Goldspoke. A visible shoulder alone does not establish a clear centre line.

`frostwheel.workshop.gaps` stores every first contact in metres as [x, y, z] and the isolated rival counts. For example `stand/8/a/SS` means local stand pair 8 aimed at A1, shooter and target standing. The ray from (22.55, 1.25, 9.35) towards (20.18, 1.25, 11.71) stops at (21.55, 1.25, 10.34578059) with no triangle before the target. The rival contributes 7,239 WebGL pixels and 13,836 software samples. The ray test follows the server's 1.25 m and 0.87 m shot heights to the target cylinder. The isolated images use the camera eye.

A follow-up could fit an inset apron under the stand along both long edges and its east return (30 cases at heights 0.87–1.25 m), and an inset tray behind both short ends of the bench (12 cases at heights 0.957–1.25 m). Keep the surfaces within the current collision boundaries and retest all 200 rays and both camera directions. This release leaves the open parts unchanged.
