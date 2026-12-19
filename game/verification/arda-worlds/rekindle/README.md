# Rekindle · Coalclay

[Before and after](index.html) · [Compare the fire](index.html#burn) · [Choose ramps](step.html) · [Reproduce the tests](../../../../context/TECHNICAL.md#rekindle-checks)

Choose **Explore world → Light a kiln**. A hoopoe on the cream jar has three copper stitches. Follow the feathers on the teal jar to the drying rack. The AI has diverted power to five blue cells. Trace the loose lead, choose the key and match it to the door. The two wrong choices lead to different clues and retries.

| Stop | What to try |
| --- | --- |
| [Mended jar](story/rekindle-320-jar.jpg) | Compare the bird with the feathers beside it. Find the same key in the [drying yard](story/rekindle-1120-rack.jpg). |
| [Street charger](story/rekindle-1120-bank.jpg) | Follow the cable to the reel. Try the jaws and check the cut end. |
| [Three doors](story/rekindle-320-doors.jpg) | Compare the outer kilns. The centre power feed is broken. |
| [Feather kiln](story/rekindle-1120-lit.jpg) | Turn the key and inspect the [wide view](story/rekindle-320-yard.jpg). Close the vents or start another firing. |

Only the visitor’s Explore camera can light the kiln. The flame, lining, bars and vent glow use [34 depth-tested faces](fire/fire.json) with 83 triangles. The flame stays still with reduced motion. Closing the vents restored the same pixels at 1× and 2× from both cameras on WebGL and Canvas. The wide comparison steps use 1× to keep the outer doors in frame. The next detail restores the visitor’s prior magnification or their new choice. [Keyboard and touch emulation](story/rekindle.json) passed both retries, zoom changes, relighting and camera return. The [Courtyard walk](walk/walk.json) and other five story maps remain independent.

## Two ways to reach the deck

[Run all 512 choices](step.html) with the same 128 pairs. The automatic planner always approaches from the west. In QA either player can be directed to the east entrance. The production controller still moves both players. First mutual sight uses the two players facing each other. The photograph controls also show the view along the path.

| Cyan / Amber ramp | Cyan first | Amber first | Ties |
| --- | ---: | ---: | ---: |
| West / west | 49 | 78 | 1 |
| West / east | 60 | 68 | 0 |
| East / west | 20 | 108 | 0 |
| East / east | 24 | 103 | 1 |

- Amber 7 going to A against Cyan 5 going west to B reaches the deck 43 ticks sooner via the east ramp. First sight moves from 601 to 727, a delay of 2.10 seconds. Cyan still arrives first.
- Amber 4 to A against Cyan 1 going west to B changes the winner. The east route brings Amber to the deck at 763 instead of 787, before Cyan at 785. First sight moves earlier by 20 ticks.
- [Both going east](comparison.json) changes the winner or tie in 35 cases. First sight moves earlier in 79, later in 38 and stays unchanged in 11. [Each pairing](after-coalclay-choices.json) includes the first sight time, including eight in which it comes after the first deck entry. These route trials do not simulate a firefight.
- [32 approaches](coalclay-approaches.json), [12 turn trials](coalclay-turns.json), [four circuits and both 30-leg patrols](coalclay-return.json) passed. [Four 90-second rooms](coalclay-rooms.json) cover classic and gun-game. [92,160 sightline samples](sight.json) found no changed positions, exposure or screening. The [offline viewer](step-checks.json) passed 512 states and 64 photo selections at each width.

## Visibility and cost

All 11,928 [actor mask pairs](rekindle-sight.json) matched. Natural colours changed in 272 samples. In 14 of them the count of visible body pixels changed by one or two, all at phone size with smoothing. No actor disappeared. [140 camera pairs](photos.json) include the ramp and workshop views. The [art checks](art/art-check.json) cover 32 photo pairs, 96 material views, 72 fixed actor masks, 240 historical feature views and 4,048 original faces. One thin shaft falls below the Canvas threshold at 1× on an auxiliary return camera. It resolves at 2×. All three shafts remain readable at the regular kiln stop.

[Twenty fixed poses](cost.json) retained 307 multi-draw calls with 11 extra ranges and 17,100 additional vertices. Single-draw calls rose from 573 to 576, with 31,308 more vertices. The [first](inspection-first.json), [second](inspection-second.json) and [isolated](inspection-quiet.json) inspection runs sampled 288 frames per edition. The isolated median rose from 4.6 to 4.9 ms and p95 from 8.3 to 8.6 ms. The [16-seat replay](performance.json) compares two drawing modes within the same build. These are local measurements. A physical handset and external network remain untested.

[All 24 maps](first-arrivals.json) matched 3,456 race comparisons including repeats. [286 routes](paths.json) matched over 196,788 frames. [20 walks](walks.json) matched over 8,338 frames. [Audio](audio.json) starts with ambience and footsteps muted and respects saved settings. The next check at Tideglass Works starts with [the two approaches](tideglass-return.json) and [sightlines](tideglass-sight.json).
