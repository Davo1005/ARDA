# WORLD-KESTREL-SILL

UX/UI 02 authored the south threshold for PM 06. Product Lead reviews the artwork, F02 owns renderer integration, and Gameplay QA runs the independent two-player check. [PM brief and original approach](../../../series/worlds-pm.md#world-kestrel-sill)

Eighteen grey flagstones form six staggered courses through the 4 m entrance. The approach starts at z=−10.392, crosses the doorway at z=−8 and ends inside the hall at z=−5.163. The joint positions change from course to course. Two especially worn courses expose a lighter lip toward the yard. Sand fills part of the leading joints and spills over the outer shoulders. The design uses original metre-based geometry and Kestrel's existing mineral atlas.

| Source | SHA-256 |
| --- | --- |
| [South threshold mesh](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/south-sill.js) | `c3385f6fd084dbdf8abd43b9935cd67a4f3fa9936816b9aa2f63a8e017ddf89d` |
| [Scene integration and stone finishes](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/art.js) | `df0cae53e79359f666b1faa604b9d70a11fe70d1b34f4c054b880f9ce1ea824a` |

## Matched renderer views

The baseline used the accepted 54886 build. The candidate used the updated source through the same production renderer. Both used the two positions from PM 06's Explore walk, a 1255 × 604 game canvas, normal eye height and yaw 0. The artist staged the camera for this exact comparison. PM's recorded walk (`../../../../../game/verification/world-kestrel/pm06/south-sill-baseline/visit.json`) · Baseline receipts (`../../../../../game/verification/world-kestrel/ux02/sill/aligned/before/material-review.json`) · Candidate receipts (`../../../../../game/verification/world-kestrel/ux02/sill/aligned/after/material-review.json`)

| Position | Baseline | Candidate | What is visible |
| --- | --- | --- | --- |
| A (−3, −23) | Far before (`../../../../../game/verification/world-kestrel/ux02/sill/aligned/before/far.png`) | Far after (`../../../../../game/verification/world-kestrel/ux02/sill/aligned/after/far.png`) | The grey band marks the floor at the foot of the doorway and continues into the hall. |
| A (−3, −14.1002) | Near before (`../../../../../game/verification/world-kestrel/ux02/sill/aligned/before/near.png`) | Near after (`../../../../../game/verification/world-kestrel/ux02/sill/aligned/after/near.png`) | Individual slabs, sand pockets, staggered seams and two worn lips are distinguishable. |

In a 5 × 5 pixel patch on the approach stone, median image luma dropped from 171 to 134 in the far view and from 170 to 125 in the near view. The neighbouring sand measured 160 and 161, respectively, in both versions. Sample locations and image hashes (`../../../../../game/verification/world-kestrel/ux02/sill/aligned/comparison.json`)

## Independent two-player run

Gameplay QA joined two ordinary pages in `Q57-KESTREL-SOIL` on port 5238. Build `fd0647816e8a48c317adbc9e8ae9795fb84b48ef1ae95e1b721716d2a20931da` uses the accepted 54887 package plus the two artwork files above. Both pages recorded the same round and world. The run passed its five checks and closed at 10:21:44 UTC. Candidate file changes (`../../../../../game/verification/parallel-release/world/dev/fd0647816e8a48c317adbc9e8ae9795fb84b48ef1ae95e1b721716d2a20931da/delta-from-54887.json`) · Server states and client receipts (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/kestrel-south-ground/observations.json`)

- At (−3, −23), yaw 0, the grey stones mark the start of the floor beneath the open doors. Natural far frame (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/kestrel-south-ground/01-spawn-A.png`)
- At (−3, −14.14665), yaw 0, the offset joints, pale worn lips and sand between the leading stones are visible. This walking stop is 4.65 cm short of PM 06's reference. Natural near frame (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/kestrel-south-ground/south-approach-A.png`)
- A continued straight through the 4 m opening at z=−8, from z=−9.73354 outside to z=−6.95105 inside. B's page recorded the same two positions. Before crossing (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/kestrel-south-ground/south-outside-A.png`) · After crossing (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/kestrel-south-ground/south-inside-A.png`)
