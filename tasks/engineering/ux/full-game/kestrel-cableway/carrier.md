# WORLD-KESTREL-CARRIER

UX/UI 02 · original mesh · 2026-12-11 UTC · PM 06 · Product Lead

The empty freight basket hangs from two grips on the existing eastern haul rope. A tapered iron frame surrounds the slatted bed, with a pair of triangular lifting bridles and interrupted strips of exposed metal on the upper rim. The bottom is 2.16 m above the yard. Seen through the east doorway, the basket hangs left of the opposing player. [PM brief and baseline](../../../series/worlds-pm.md#world-kestrel-carrier)

| Loaded source | SHA-256 |
| --- | --- |
| [Original freight basket geometry](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/carrier.js) | `d0815b2eecdcfd33603aae38a9e1451b0c881777690ddb6e7ef4719d1236e75c` |
| [Suspension on the existing cable segment](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/machinery.js) | `700cbb9718f6cb0924f202e1a5b04f4c7e56c4f024123dc34428eb9d31a83b6f` |
| [World artwork and worn-metal finish](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/art.js) | `c4431271ed55aa01afb65ba778ad60265e08a4d2ab867f6ed5ab4ce54998a90c` |

The geometry uses the project's mesh and strut primitives, Kestrel's existing material atlas and a newly assigned worn-metal tint. The mesh dimensions come from the metre-based world and the actual segment between its two suspension points.

## Artist's same-pose check

The reference screenshot shows A at (−3.038411569, 2.727066864), yaw 1.6479. B stands at (23.761054748, 2.999999122), yaw −1.5708. The official page measured 1366 × 850. Baseline screenshot SHA-256 `fb2b64e7164809488ce149e5977102e5a497627165a44e67e842f12586292357`. Original two-player frame on 54884 (`../../../../../game/qa/evidence/QA-60/Q60-CREATIVE-INTEGRATION-01/kestrel-official/hall-east-door-A.png`)

The artist repeated these coordinates with the production renderer and a staged avatar kept at the same pose. Both game canvases measured 1255 × 604. The opening shows the hanger, light rim and open steel sides against the background. The visible basket ends at x=523, and the player's dark silhouette begins at x=552, leaving 28 clear columns between them. Baseline renderer frame (`../../../../../game/verification/world-kestrel/ux02/carrier/baseline/hall-east-door.png`) · Revised renderer frame (`../../../../../game/verification/world-kestrel/ux02/carrier/candidate/hall-east-door.png`) · Pixel comparison and image hashes (`../../../../../game/verification/world-kestrel/ux02/carrier/renderer-comparison.json`) · Candidate HTTP receipts (`../../../../../game/verification/world-kestrel/ux02/carrier/candidate/material-review.json`)

## Two-player check

Gameplay QA joined two ordinary pages in room `Q57-KESTREL-CAR` on port 5238, build `5c11b74fb842efc2eb212e16673f3211290e474340c60eace821ae23ae24640d`. In the native 1366 × 850 view, the cage hangs in the left side of the opening. The mountain is visible between the bars. B stands to its right. The dark silhouettes end at x=574 and begin at x=603, leaving 28 pixels of horizontal clearance. Frame SHA-256 `1dfce66c6f6b3dc3d70bf379dc649edbc0edceb5d30e0ab5db36b039831c7c78`. 54884 before (`../../../../../game/qa/evidence/QA-60/Q60-CREATIVE-INTEGRATION-01/kestrel-official/hall-east-door-A.png`) · 5238 after (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/kestrel-carrier/hall-east-door-A.png`) · Native image measurement (`../../../../../game/verification/world-kestrel/ux02/carrier/qa-frame.json`)

A walked to (−3.0000, 2.6116), yaw 1.6482, within 0.122 m and 0.0003 rad of the reference. B stood at (23.6314, 3.0000), yaw −1.5708. A then crossed the east door from x=6.7387 to x=11.0851 while B watched. The run passed all five checks and both pages closed at 10:05:11 UTC. Server positions, browser receipts and traversal (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/kestrel-carrier/observations.json`) · B observing the crossing (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/kestrel-carrier/east-door-observer-B.png`)
