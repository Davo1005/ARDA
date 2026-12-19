# Archlight · Frostwheel

[Compare the two cameras](index.html) · [Inspect the stonework](index.html#court) · [Follow the first shot](index.html#trace) · [Reproduce the tests](../../../../context/TECHNICAL.md#archlight-checks)

**Amber 2 can now see Cyan 7 when the first centre shot clears the market wall.** In Spokeline the stone band covered the rival for another eight ticks, about 133 ms. Look just to the right of the striped ramp in the after picture.

![Amber aiming down the lane on tick 342, before and after](art/crop-webgl-ba-c7a2-a2-aim-342.jpg)

The [previous probe](../spokeline/motion/door-proof.json) isolated the outside of the court doorway. The deepest band projected 277.5 mm past the brick face. The low courses now project 14.85 mm including the 12.5 mm granite base. The upper bands project 2.55 mm. All 14 courses, the inner returns, lintel, ironwork and sliding doors remain. The street entrance did not change.

[Geometry checks](geometry.json) found 168 vertices moved along one axis on the hall mesh. The hall still has 3,726 faces. The two 3.6 m openings, wall collisions, floor and snow routes are unchanged. Only Frostwheel changed revision. Its saved map key remains `montreal`.

## What the rival looks like

The [aimed body measurements](motion/archlight-sight.json) below use a 640 × 360 frame with smoothing off. A visible shoulder or boot can precede a clear line to the torso. At 341 the shot still meets wall 27. At 342 it clears the corner by 6.6644 mm.

| Camera | Tick | Spokeline pixels | Archlight pixels |
| --- | ---: | ---: | ---: |
| Amber 2 | 341 | 0 | 52 |
| Amber 2 | 342 | [0](motion/photos/before-c7-a2-ba-a2-aim-342.png) | [78](motion/photos/after-c7-a2-ba-a2-aim-342.png) |
| Cyan 7 | 342 | [18](motion/photos/before-c7-a2-ba-c7-aim-342.png) | [109](motion/photos/after-c7-a2-ba-c7-aim-342.png) |
| Amber 2 | 349 | 0 | 149 |
| Amber 2 | 350 | 14 | 151 |

The checks cover 20,310 paired observations. The opponent became visible in 89 previously occluded views. Across 410 improved masks, 13,687 occupied pixels were gained and none were lost. Reversing just the stonework reproduced all 1,568 changed readings. The matrix includes 10,302 equipment and 1,224 stopped-player comparisons. The separate [photographic test](art/archlight.json) counts colour changes including equipment and shadow in the renderer’s own resolution. Its totals use a different measure from the table. The [offline gallery](gallery.json) checks 116 full pairs and 16 enlargements at each width.

The posts still have physical depth in the picture. In both renderers the two aimed views at tick 342 match a diagnostic render with those stones removed. On Cyan’s side the stones still cover one to four pixels in a few later photographs relative to the diagnostic scene. All 92 timed comparisons retain every rival pixel seen in Spokeline. The shipped scene keeps the stonework.

## Controls

[Native report](trim-navigation.json) · [Bot navigation](nav.json) · [Walk paths](paths.json) · [Cover](retained/cover.json) · [Team routes](routes.json)

- The 32 paths and 20,441 positions reproduce Spokeline’s 128 assignments. There are 109 split windows. With Cyan heading to B, the first opening runs from 342 to 381 inclusive. The deck interrupts at 382 and the next opening begins at 436. The other assignment opens at 511, closes at 536 and reopens at 605.
- All 16 bots left the east lane without retries. Each of 64 legs used one plan. The protection matrix covers 256 directed starts. There were 256 door returns, 96 shelter returns, four circuits and 11 patrol legs per side. Across 92,160 sight samples, the same 7,300 stayed open. All 176 walks, 11,588 floor readings and 6,171 grid locations matched.
- Ten suites including [Frostwheel](sightlines-races.json) cover 3,456 comparisons with 3,072 distinct assignments across 24 maps. Each baseline comes from the immediately preceding build, Spokeline at `a47d1637`. [Both crossing views](crossings.json) match byte for byte on the 23 other maps.
- [Desktop](tour-1120.json) and [touch](tour-320.json) checked 72 camera returns each. The [rescue story](story/spokeline.json) retains all 16 choices and outcomes. The [Bicycle walk](walk/walk.json), [portrait route](walk/portrait/walk.json) and [journal](journal/receipt.json) resume after the market stop. [All 22 walks](walks.json) retain 76 stops. [Audio](audio.json) stays silent for ambient sound and footsteps until enabled and preserves saved preferences.

Four local sessions per build ran for 90 seconds each, two in each mode. The host stayed still. These are observations of local bot matches. Outcomes can vary between runs.

| Build | Snapshots | Active bots | Hits on bots | Hits on host |
| --- | ---: | ---: | ---: | ---: |
| Spokeline | 2139 | 12 | 66 | 0 |
| Archlight | 2165 | 12 | 66 | 1 |

## Rendering cost

The [fixed Frostwheel views](views.json) held at 308 draws, 739 ranges and 886,533 vertices across the five cameras. [Lighting](lighting.json), [static rendering](static.json) and [fallback](fallback.json) cover all 24 maps.

The [High replay](art-replay.json) compared the same [16-seat recording](montreal.json.gz) at 800 × 450. Each round measured 131 frames after warmup. Whole-frame p95 was 2.25, 2.15, 2.25 ms for Spokeline and 1.95, 2.55, 1.75 ms for Archlight. The sampled replay images did not expose the change at the posts. A [separate control](performance.json) toggles multi-draw within Archlight on three quality settings.

The following test points directly at the courtyard, hall, both posts and the two aimed views. Every row contains 288 samples per build across two magnifications and includes a one-pixel readback. Columns stay in release order.

| Run | Spokeline median / p95 (ms) | Archlight median / p95 (ms) |
| --- | ---: | ---: |
| [First](inspection-first.json) | 3.3 / 6.7 | 3.3 / 6.6 |
| [Repeat](inspection-quiet.json) | 3.4 / 6.5 | 3.3 / 6.1 |
| [Order reversed](inspection-reverse.json) | 3.4 / 6 | 3.3 / 5.6 |
| [Later repeat](inspection-late-quiet.json) | 3.15 / 6.8 | 3.1 / 7 |
| [Later reversed](inspection-late-reverse.json) | 4.4 / 6.6 | 4.3 / 6.7 |

Timing varied with the concurrent checks. These numbers describe this desktop. Touch input was emulated. Physical handsets, latency in human matches and distant viewing on other GPUs remain untested.

[Next, follow the water crew at Spindle Quay](../../../../tasks/engineering/city-exploration.md#next-in-line). The [previous route measurements](../spokeline/spindle-seed.json) remain valid for the unchanged map.
