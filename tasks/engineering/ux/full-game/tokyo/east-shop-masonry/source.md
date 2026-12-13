# Tokyo east shop mineral render

The source image depicts the fine aggregate and wear of warm grey-beige exterior plaster. It was generated for the two wall panels flanking the south-facing entrance to the east shop. The intended surface scale is approximately 2.4 × 2.4 metres per tile. The scene supplies the directional lighting.

| Asset | Dimensions | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| Original PNG (`mineral-render.png`) | 1254 × 1254 | 4,514,646 | `dbcd68426c5b9606c81d47b474b287ad6eda1381c8110dff991b27db72031307` |
| [Game WebP](../../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/tokyo/east-shop-mineral.webp) | 1024 × 1024 | 547,394 | `9ba998da9c9f2132801eb864f50ee99109a9315d81daf1693130f9fd09e199a8` |

The CTO generated the original with ImageGen. Edge Canvas downsampled the full square with high-quality filtering and encoded it as WebP at quality 0.94. A second bitmap decode verified the WebP dimensions.

## In-game comparison

UX04 and Backend 04 combined the plaster with the existing masonry joints in `east-wing-surface.webp`. In the two-player round on build `2c721da3`, the stone grain is visible on both sides of the entrance. It is clearest on the nearest wall in the oblique view. The canopy still casts a shadow across the frontage. The transition to the smoother upper storey remains visible. Earlier front and oblique views (`../../../../../../game/verification/arda-cities/east-facade-5282/paired-views.json`) · New front view (`../../../../../../game/qa/evidence/ARDA-CITIES/tokyo/east-shop-facade/dev-5283/03-south-facade-front-A.png`) · New oblique view (`../../../../../../game/qa/evidence/ARDA-CITIES/tokyo/east-shop-facade/dev-5283/04-south-facade-oblique-A.png`) · Gameplay QA comparison (`../../../../../../game/qa/evidence/ARDA-CITIES/city-refinements-5283/comparison.md`)

## Generation prompt

Generate one original production-quality PBR base-color texture for architectural rendering in a Tokyo pedestrian market video game. A square, edge-to-edge, orthographic scan-like macro/meso view of about 2.4 by 2.4 metres of aged warm grey-beige, fine-aggregate mineral render of a modest postwar Japanese shop exterior. The whole square is a single continuous flat surface, no edges of the wall. Documentary realism at actual hand distance: densely irregular tiny sand grains, small embedded bone-grey mineral flecks, occasional darker pores, very faint warm umber and cool neutral tonal variations, sparse uneven scuffs with softly feathered edges, thin chalky mineral bloom in a few inconspicuous islands and a hint of exposed sand at spots of erosion. The neutral diffuse base tone is close to warm greige N6.5; fine but legible tonal diversity, controlled contrast. Natural random distribution at multiple physical scales. A seamless repeating game texture, border-consistent in both directions, no primary landmark or directional wear band. Flat even cloud-filtered diffuse illumination, color/albedo only; no cast shadows, baked highlights, vignette or gradients. Very finely detailed, photographic, strictly front-on at normal incidence. No perspective, no bricks, mortar lines, blocks, stone outlines, ornamental patterns, door, letters, objects, signs, people, text or border. Final result is the usable texture filling the entire image.

