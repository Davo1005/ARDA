# Marquee · December 18

[Open the offline comparisons](index.html). The first six views switch between WebGL and Canvas. The remaining eight show both approaches to the platform. Drag the divider across a photo to compare Porter (`ebeeb61`) and Marquee. The nameboard is the only new lettering. [Reproduction commands](../../../../context/TECHNICAL.md#marquee-checks).

## Explore the platform

Choose Rosevault and follow **Explore world → Visit front line → Visit crossing → Cover view**. Start at the clock. **Next sign** leads to the hanging board, departure numbers, points levers, luggage, platform ticket slot, punch and optical reader. **Clock relay** completes the loop. At any point choose **Back to route** to restore the approach, zoom and clue. **Other side** on the crossing gives the return view.

| Player view | First approach | Return approach |
|---|---|---|
| Desktop | [Station](visit-first-1120.jpg) · [2×](zoom-first-1120.jpg) | [Station](visit-return-1120.jpg) · [2×](zoom-return-1120.jpg) |
| Phone | [Station](visit-first-320.jpg) · [2×](zoom-first-320.jpg) | [Station](visit-return-320.jpg) · [2×](zoom-return-320.jpg) |

The [two tours at each size](panels.json) cover 32 camera arrivals, four saved postcards, four scenic returns and direct advancement to the field radio. The near ticket slot and return timetable views were shifted sideways after a one-metre forward step clipped the edge of a route. Every camera now permits the full step. The overhead magnifier changes the rendered eye height while the visitor remains on the ground. Match controls, player movement, the film, legacy map key and original station walk are unchanged.

## Reading the sign

The original station board had seven letters on the front and an unlettered back. Nine hand-drawn ivory letters on each face now spell Rosevault. The posts, brass frame, footprint and mounting height are retained. The [first side](webgl-straight.jpg) and [return](webgl-reverse-matched.jpg) use the same distance of 10.8 m. [Letter measurements](sign.json) cover all three detail settings in WebGL and Canvas. At High the two WebGL silhouettes match for every letter. The lowest overlap among the tiers was 84.1% in WebGL and 98.3% in Canvas. All 24 depth checks passed. The [away-facing control](webgl-away-control.jpg) matched in both renderers.

The [seven barriers](platform.json) retain their solids. All 42 sampled outlines and 78 player mask comparisons matched. The [isolated geometry test](platform-cost.json) kept the old sign on both versions so it could measure the barriers alone. Removing three unseen faces per barrier saved 42 triangles, with 40 fixed and 208 close frames, 84 isolated masks, 240 actor masks and controls, and the baked shadow unchanged.

| Total over 20 fixed views | Porter | Barrier change alone | With new lettering |
|---|---:|---:|---:|
| Multi-draw vertices | 2,722,023 | 2,715,669 | 2,718,957 |
| Draw calls | 641 | 641 | 641 |
| Ranges | 1,763 | 1,762 | 1,762 |

The combined change [saves 3,066 vertices](views.json) versus Porter. It still submits 9,039 more than Brass. The [16-seat replay](performance.json) alternates multi-draw off and on for two 131-frame rounds per tier at 800 × 450. Actor identities, masks and rendered pixels matched. With multi-draw enabled the 95th percentile frame times were 3.69 ms on High, 3.50 ms on Balanced and 3.40 ms on Low. These local measurements do not predict frame times on another device.

## Opal Viaduct

The [return check](opal-return.json) measures both teams stopping, crossing the survey cabinet and changing stance. Both centre and east lanes stayed mutually visible in 12,032 samples. All 16 lateral legs lost sight once and regained it once. The cabinet screened 1,968 of 3,648 reciprocal samples. Standing transitions were ticks 26 and 137, crouched transitions 42 and 177. Each leg includes a one-second stop with 20 ticks in the opposite stance.

[Porter control trials](opal-controls.json) tested the unchanged layout with the cabinet removed, lowered or moved onto the centreline. Each change broke one of those guarantees. The cable, stranded car and survey van remain visible from the tested positions. These are controlled routes. Human match balance remains unmeasured.

## All 24 sectors

- The [crossings](crossings.json) retained 144 walk, run and crouch traversals. Only Rosevault's revision changed. All 46 other approach images matched byte for byte. See [first](crossing-24.jpg) and [return](return-24.jpg). Both [desktop](tour-1120.json) and [phone](tour-320.json) completed 72 route stops, 48 cover visits and their original detours.
- [384 starts and 132 cover blocks](routes.json), [opening visibility](balance.json), [286 directed walks](paths.json), [dispatch](dispatch.json), [canopy](access.json) and [pier and rail](pier.json) access passed. The walks matched all 196,022 movement frames.
- The [station](races.json) and [dispatch](truck-races.json) suites retained all 768 paired race results. The shared navigation run covers 2,368 trips and 31 rooms. [Moving sight](sight.json) matched all 92,160 directional observations at the station. [Four additional rooms](encounters.json) recorded bot interactions in Cinder Library and Dyer’s Cut.
- [Static rendering](static.json), [lighting](lighting.json) and [fallback](fallback.json) checks passed. [Audio](audio.json) starts with ambience and footsteps muted and restores the player's individual choices after reload.
