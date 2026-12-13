# WORLD-KESTREL · Kestrel Cableway

UX/UI 02 authored the station plan, 3D artwork and surface fields. PM 06 owns the world requirement. Product Lead reviews delivery. Coordinates below are metres in the game's X/Z plane.

## Design and provenance

The first drawing fixes the two entrances, the L-shaped passage and the 1.6 × 1.6 m pedestal at (3, −2). Its top is 0.8 m above the floor. The wheel frame rises from that pedestal and reaches toward the canyon. This offset puts both wheel hubs beside the score panel when Cyan looks through the entrance. The large and small wheels measure 3.96 m and 2.48 m across. Their tops are at 10 m and 8.88 m.

| Source | Author and method | SHA-256 |
| --- | --- | --- |
| First measured drawing (`01-first-sketch.svg`) | UX/UI 02, original SVG, signed 2026-12-11 09:40:12 UTC | `8cc80b1247cc64b269c9e8a8cbc274626c9ad6bc73fedb44f05e33ddfaf7ba89` |
| South approach colour study (`02-south-approach.png`) | UX/UI 02 art direction, OpenAI ImageGen, generated 2026-12-11 09:40:48 UTC | `e62fa4fa4ab93f5f15729aabe9d22e829c4b8475a2354500fcad4624cfe6ffa6` |
| Material and skyline generator (`bake-materials.cjs`) | UX/UI 02, deterministic original noise fields, ridge profiles and WebP encoding | `de86e6c221baabce92b6255e39c778d82ef8db9c93aa8d2d4b3568faefc7c7ce` |

The station reuses the project's mesh primitives, B02's physical map and F02's renderer. The colour study is a design reference. The game draws the two wheels, cable yard, hall, machinery and timberwork from 3D geometry.

**ImageGen prompt**

> An original architectural gouache and pencil location sketch for the fictional Kestrel Cableway game environment, a dry windswept cliff-edge ropeway winch station. Single panoramic horizontal eye-level approach view, looking level north from 15 metres before the south doorway, equivalent to a 79-degree horizontal field of view. A low, enterable 18 by 16 metre service hall of pale weather-worn concrete, deep timber roof trusses under a sloping charcoal standing-seam metal roof, broad open doorway slightly left of the facade centre; the clear walking route goes into the shaded hall. A dark winding drum with several wound cables inside on the right. The iconic two unequal cinnabar-red open spoked cable sheaves on a dark steel rooftop frame stand out against the quiet blue-grey sky, larger one high on the right, smaller one immediately to its left. Both have substantial red wheel rims and a very clear circular hole between rim and hub. Sun-bleached gravel apron and dry ochre cliff ledges beyond the station, small tufts of grass bent sideways by the prevailing wind, long raking afternoon shadows. Practical scale, visibly chipped board-formed concrete, restrained colours except for the painted iron. The door, beam ends, asphalt-to-gravel edge and both wheel rims must read clearly. Careful understated architectural field sketch on warm paper with selective colour, finely drawn construction, authored game-world design. No lettering, no logos, no annotations, no UI, no people, no other buildings. Full-frame wide composition.

## Loaded artwork

| Asset | Authorship and use | SHA-256 |
| --- | --- | --- |
| [art.js](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/art.js) | UX/UI 02, yard, layered cliffs, lighting and material assignments | `8c8fddae0398ed0d3fac381104f0d7f7db637f48ceedf466f44fb21d6a205c6d` |
| [station.js](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/station.js) | UX/UI 02, exposed timber trusses, folded doors, concrete shell and roof opening | `c1f1d7e28b940ba14682cb691de0356fb7b8dd4fc25380c8fd3bd798c1b93fce` |
| [machinery.js](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/machinery.js) | UX/UI 02, pedestal, drum, red sheaves, ropes and far saddle | `161a0edeaa3091de5464141b9537179ba4bdcd2a4509f37572e9b616a30b90a2` |
| [surfaces.webp](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/surfaces.webp) | Four 512 px cells, worn concrete 2.22 m, timber 1.58 m, iron 1.24 m, gravel and shale 2.27 m | `55b6061390ccbef079e6fc4734b821592eb0a03d718927eb8c677ac55be4102b` |
| [skyline.webp](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/skyline.webp) | UX/UI 02, 2048 × 512 continuous dry escarpment panorama | `79605a2a4fd44287a4ab0b31e6b62dfa7bf68ef0da2b7ae04b046512bcb2e44d` |

The 18 × 16 m hall uses the physical map's two 4 × 3.4 m openings at (−3, −8) and (9, 3). B02 owns [the physical map](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/maps/kestrel-cableway.json). F02's [scene entry](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/scene.js) exports the artwork as `worldScene`.

## Two-player visual check

QA-57 joined two browser pages in room `Q57-WORLD-THREE`. The revised 1366 × 850 run on port 5238 loaded payload `50379ce28fe64b597b02045e53cfe1a51a457a34b0ba474b61fb5d0ab164f8b3`. A spawned at (−3, −23), yaw 0, and B at (24, 3), yaw −π/2. Both saw two humans and zero bots. In round 1, Cyan crossed the south door and the winch hall, then reached the east courtyard at (23.79, 2.83). Amber watched the east exit. Server snapshots, camera poses and browser receipts (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/third-world-revised/observations.json`)

| Feature | Observed result |
| --- | --- |
| Straight ahead from A, ordinary HUD | At the same spawn and yaw, the first build hides the smaller wheel behind the roof edge and score panel. On the revised build, both hubs and the gap between the unequal red rims are visible to the right of the scoreboard. The right edge of the score panel is near x=887 and the smaller rim begins near x=905. First frame (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/third-world-first/01-spawn-A.png`) · Revised frame (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/third-world-revised/01-spawn-A.png`) |
| Inside the south door | At (−3.00, −4.93), yaw 1.112, the player sees the wound drum, both flanges and its concrete base. A foreground upright partly covers the rising rope. QA side view (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/third-world-revised/winch-side-A.png`) |
| Toward the east courtyard | The exit is visible from the turn inside the hall. The second player sees Cyan emerge into the courtyard. Inside turn (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/third-world-revised/07-east-door-from-hall-A.png`) · Amber's view (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/third-world-revised/10-east-exit-observer-B.png`) |

For the artist's additional west-wall check, the production renderer used the same asset hashes with a staged camera at (−7.65, −1.30), yaw 1.15. This shows the wound drum, the length of rope extending upward and part of the wheel in the roof opening in one frame. Artist's renderer frame (`../../../../../game/verification/world-kestrel/ux02/drum-west/west-wall.png`) · Camera and loaded hashes (`../../../../../game/verification/world-kestrel/ux02/drum-west/material-review.json`)

QA-57 closed the 5238 visit at 09:52:01 UTC after Cyan returned to the south yard. The run passed all five checks. Both browser receipts matched the five artwork files above, including the two WebP images. QA run and route (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/third-world-revised/observations.json`) · [PM 06 acceptance record](../../../series/worlds-pm.md#world-kestrel)

## Official two-player run

Multiplayer QA played the integrated build on port 54884, payload `aa3305a934f92bf485b8570a436abb8f319c7bca34672cb1b7f414291c149da7`. Both players joined `Q60-KESTREL` in the same round. All 13 checks passed and both pages closed at 09:54:41 UTC. Official QA observations (`../../../../../game/qa/evidence/QA-60/Q60-CREATIVE-INTEGRATION-01/kestrel-official/observations.json`)

- At (−3, −23), yaw 0, the 1366 × 850 first-person frame shows the small red rim, the larger wheel and both hubs to the right of the score panel. The lower edge of the large wheel meets the roofline. Screenshot SHA-256 `48b7816d44282f1bb9b1d24745e3515da38eee61bd5b960771d107b9230b8caf`. Cyan at the south spawn (`../../../../../game/qa/evidence/QA-60/Q60-CREATIVE-INTEGRATION-01/kestrel-official/01-spawn-A.png`)
- From the west wall at (−7.481, −1.458), yaw 1.1502, the player sees the wound drum between its flanges, a rising rope beside the upright, and the red rim through the opening above. The upper point of contact is beyond the top of this frame. Screenshot SHA-256 `bb4d0bdd8511773997ed4d6c6a41ab3bad794ab3f57738d38b72cdbded1abbd2`. Drum, rope and wheel in one ordinary player view (`../../../../../game/qa/evidence/QA-60/Q60-CREATIVE-INTEGRATION-01/kestrel-official/winch-cable-side-A.png`)
