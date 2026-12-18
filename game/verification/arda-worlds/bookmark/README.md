# Bookmark · Cinder Library

[Open the comparison album](index.html) · [Visit the library locally](http://127.0.0.1:5081/?world=cinder-library) · [Repeat the checks](../../../../context/TECHNICAL.md#bookmark-checks)

The machine counts four volumes. A fifth lies open in the window of the reading hall. Look for the gold ribbon below its pages, then compare the three rows of ink with the schedule on the field radio.

## Find the missing volume

Choose **Skip → Explore world → Visit front line**. Start each detour at the signal relay.

| Route from the relay | Narrow view | At 2× | Return |
|---|---|---|---|
| Machine log → Patched window | [Window bay](patched-window-320-1x.png) | [Schedule and ribbon](patched-window-320-2x.png) | [Index fault](patched-window.json) → Back to route |
| Visit crossing → Visit outpost → Crew mark → Empty shelf | [Reading hall](empty-shelf-320-1x.png) | [Four labelled spines](empty-shelf-320-2x.png) | [Binders’ stamp](empty-shelf.json) → Back to route |

The top centre bay of the [book barricade](empty-shelf-1120.jpg) has four teal bindings and a gap on the right. The [relay display](webgl-index-2.jpg) repeats that pattern with four cyan symbols and an empty red outline. Check the [field case](webgl-radio-2.jpg), [patched window](patched-window-1120.jpg) and [repaired aerial lead](webgl-mast-2.jpg). The elevated mast inspection is an album camera. Both playable detours remain on level ground.

## Courtyard and visibility

[Semaphore](../semaphore/README.md) at `06b0d80` is the baseline. The [forecourt](webgl-court-1.jpg) follows the green and gold lines into the hall. Eight-point mosaics also mark the ground approaches to the east crossing. The paving keeps the original ash support. Early, higher inlays covered pixels near the actors’ shoes. The final inlays sit within 3 mm of the ash.

[56 comparison plates](cinder.json) cover 14 cameras at two zooms on WebGL and Canvas. All 168 feature samples passed. The shelf and relay each resolve into four separate groups on both sides. The radio, shelf and relay retain their previous bounds. All 108 trials with standing and crouching actors retained identical depth masks. The close approach toward the vault stayed unchanged in both renderers.

## Movement and contact

- [Four Cinder circuits](cinder-return.json) cover both teams and stances, 128 directed walks, 24 crossing trips and 128 additional door round trips across all 16 seats. Two production bots visited 34 goals without replanning. All 256 directed spawn comparisons remained screened from view and fire.
- [128 Cinder races](folio-races.json) kept 65 first entries for cyan, 62 for amber and one tie. Median first contact stayed at 1.8 seconds. [Switchyard](switchyard-return.json) retained its 64/64 split and all 128 first-contact ticks.
- [Cinder Library](sight.json) and [Switchyard](tram-sight.json) each retained 92,160 moving sight samples. [Encounter checks](encounters.json) used bots. Human match outcomes remain unmeasured.

## Rendering cost

[Twenty matched views](views.json) measure the geometry submitted across each map.

| Scene | Vertices before → after | Calls before → after |
|---|---:|---:|
| Cinder Library with multi-draw | 1,196,946 → 1,220,316 | 144 → 151 |
| Switchyard with multi-draw | 1,086,651 → 1,085,451 | 242 → 242 |
| Switchyard without multi-draw | 1,690,491 → 1,684,107 | 275 → 275 |

Cinder Library gained 23,370 submitted vertices and seven calls. The next cost review covers paving and shelf details. [Two concealed faces and a change in drawing order](switchyard-cost.json) reduced the Switchyard totals at the same cameras. All 56 photographs, 168 raw frames, 68 depth comparisons, 108 actor trials and baked shadow matched. Breakwater shares the folio module and retains its previous rendering totals.

The [16-seat replay](performance.json) compares the two submission paths on Bookmark at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.9 / 1.69 ms on high, 0.9 / 2.09 ms on balanced, 0.9 / 1.5 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

## All 24 maps

[Both approaches](crossings.json) passed 144 crossing trips. [286 routes](paths.json) retained 196,022 motion frames. [132 cover positions](routes.json) and [11 exposed spawn pairs out of 1,536](balance.json) remain unchanged. The [opening suite](races.json) and [folio suite](folio-races.json) each compare 384 races, with Breakwater in both. Gameplay checks cover 2,368 navigation trips and 31 bot rooms.

Both the [320 px](tour-320.json) and [1120 px](tour-1120.json) tours passed 72 stops and 48 cover visits. [Lighting](lighting.json), [static rendering](static.json), [Canvas](fallback.json) and [audio](audio.json) passed. Ambience and local steps start muted and remember the player’s choice in that browser.
