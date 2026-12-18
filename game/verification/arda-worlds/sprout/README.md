# Sprout · Glaze Circuit

[Compare Hoist and Sprout](index.html) · [Play locally](http://127.0.0.1:5081/?world=seoul) · [Repeat the checks](../../../../context/TECHNICAL.md#sprout-checks)

Look below the red X on the sorting clamp. A dark crack runs down the ivory bowl between two blue diamonds. Find its twin across the yard in the growers’ rack. A gold repair follows the same fracture. The crew have planted a shoot in the bowl and converted the dyers’ blank gable into a growing shed.

## Follow the bowl

Choose **Skip → Explore world → Visit front line**. Each detour is optional. Start from the first stop on the route.

| Detour | Phone at 1× | Phone at 2× | Return |
|---|---|---|---|
| Visit crossing → Visit machine → Machine log → Sorting belt | [Clamp](sorting-belt-320-1x.png) | [Fracture](sorting-belt-320-2x.png) | [Reject lane](sorting-belt.json) → Back to route |
| Crew mark → Seed tray | [Shoot](seed-tray-320-1x.png) | [Gold seam](seed-tray-320-2x.png) | [Sprouting bowl](seed-tray.json) → Back to route |

Seed tray uses the lower inspection lens at 2×. The close crop shows the entire bowl and cuts across the tallest leaves. Switch to 1× for the plant. The floor and player stance stay fixed. [Touch](tour-320.json) and [keyboard](tour-1120.json) checks include crossings from both ends. All twelve optional scenic detours support zoom, postcards and exits. The test tolerates a heading difference below 10⁻¹² radians when normalizing a restored angle.

## Geometry and play

- The first pilot opened gaps in the cedar rack and the sorting machine. A crouched player became more visible. Retaining both backings and fitting the vessels into the rails restored all 72 tested actor masks. The [geometry and image report](glaze.json) covers 13 poses, two zooms and three detail levels in WebGL and Canvas. Of 52 image pairs, 38 changed. Fourteen control pairs retain the earlier crossing or kiln view.
- The normal Kiln vents view separates two orange grilles. At 2× it isolates one. From farther back in the tile yard and from the opposite lane both grilles remain distinct at either zoom.
- [Four circuits](glaze-return.json) cover two teams and two stances. Each covers 28 directed walks including the 43.28 m path from Reject lane through Kiln vents to Sprouting bowl. The return error was 2 mm. The six doors, four rooms, 1 m deck, 3 m parapet and flat bypass remain accessible. The 26 m lane through the firing plant is clear in both directions. The parallel line into the furnace is blocked.
- Each scripted crouch circuit replanned once at the moon-jar studio’s north doorway. Both production bots crossed that door in both directions. All 36 live steering legs completed on their initial plans. Keep the scripted turn under review.
- [Glaze Circuit](sight.json) and [Cerulean Lift](lift-sight.json) each matched 92,160 moving sight samples. All 24 maps advanced revisions through the shared equipment hook. [Recorded paths](paths.json) retained 196,022 frames over 286 walks. [Spawns and cover](routes.json) include 384 starting positions and 132 cover pieces. [Both approaches](crossings.json) retain all 144 traversals. [Bot checks](races.json) cover 2,368 trips across 31 rooms. [Audio](audio.json) starts with footsteps and ambience silent and retains the player’s choices. Human match balance remains unmeasured.

## Rendering cost

[Twenty fixed views](views.json) of Glaze Circuit grew from 529 to 551 calls and 957,531 to 1,011,075 submitted vertices. Check the shed and rack for enclosed surfaces in the next pass.

[Cerulean Lift](clinic-cost.json) lost eight hidden faces. Submitting the bay and stair mural together saved additional work. The 20 views saved 10,680 multi-draw and 12,600 fallback vertices, with no increase in any view. The 52 image comparisons, 156 native frames, 66 depth checks, baked shadow and 72 actor trials matched Hoist.

The [16-seat replay](performance.json) compares the two submission paths on Sprout at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.7 / 1.92 ms on high, 0.75 / 2.02 ms on balanced, 0.8 / 3.44 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.
