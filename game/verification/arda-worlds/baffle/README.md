# Baffle · Parallax

[Compare the 30 views](index.html) or open the [near face](webgl-machine-1.jpg) and [far face](webgl-across-1.jpg). Each pair shows Boom on the left and Baffle on the right. Both WebGL and Canvas photographs are included. The album opens from disk.

The hill crew have bridged three broken tracks with a copper strip. The opposite cheek still shows three blue signals. Both sides of the lens carry the intervention, so players can identify the same receiver from either end of the lane. The folded ends and inlaid cap occupy the existing 2.45 × 0.95 m footprint and stop at 1.30 m. No player starts, physics, damage, lighting controls or walking surfaces changed.

- Choose **Explore world → Visit front line → Machine log**. Look at the [copper link](webgl-machine-2.jpg). Use **Star dial** to find the missing arc on the [chart](star-dial-320.jpg).
- Choose **Visit front line → Visit crossing → Visit outpost → Crew mark → Mirror lane**. Follow the [three arrows](mirror-lane-320.jpg) back to the dome. The [photographic plates](plates.json) retain both exposures and restore the first image at either zoom.

## Does the casing match the obstacle?

Compare the [old](before.jpg) and [new](after.jpg) views from the first position on each team. The [opening test](edges.json) fired 512 accepted torso shots in each version using every opposing seat and stance combination. All missed. The number of fully hidden views across three detail levels went from 1,374 to 1,377 of 1,536. The unoccluded player controls matched in every case.

The receiver stopped 52 of the aimed rays. For those positions, [a separate measurement](receiver-diagnostic.json) replaced the old casing with an opaque box at the exact collision boundary. On each of the three settings the finished casing and the reference box gave identical actor masks at both sizes, with and without antialiasing.

| Resolution | Visible samples through the box before → after, antialiasing off | Open samples above the box before → after |
|---|---:|---:|
| 360 × 204 | 84 → 0 | 311 → 311 |
| 800 × 450 | 344 → 0 | 1,684 → 1,684 |

The normal four-sample renderer blends edges. At 360 × 204 the count of partially visible pixels whose centres fall inside the box fell from 180 to 103. All 103 straddle the roof and have a clear subsample in the GPU depth test. At 800 × 450 it fell from 442 to zero. Three pixels centred above the roof at the smaller size and two at the larger size disappeared. All five straddle the roof too. Counting any nonzero alpha as a hole would misclassify these edges.

The [nearby cover test](baffle.json) also compares actors in front, behind and at the edge of the real casing against that solid reference. The old close-up at 2× frames the lens. A second angle 1.2 m farther back includes both cheek panels. There are 60 photo pairs, 180 feature views, 24 separate housing checks and 108 actor masks per comparison. The original views of the dial, marks, pointer and mirrors still pass.

## Play and performance

- [Before](earlier-return.json) and [after](parallax-return.json), both teams completed all four stance circuits, 48 directed walks, 24 crossing trips, 128 door returns and 62 bot legs. The [35 dome rays](dispatch.json) stayed clear where expected. [First deck entries](dispatch-races.json) stayed at 63 cyan and 65 amber. [All 92,160 moving samples](sight.json) kept the same visibility.
- In four 90-second rooms per version, bot impacts ranged from [11 to 20](parallax-earlier.json) and [6 to 14](parallax-rooms.json). First impacts occurred at 2.399 s and 2.502–2.561 s respectively. These live-clock samples differ in tick timing and snapshot counts. They establish interaction in both modes. They cannot isolate a balance change.
- In [20 fixed views](views.json), Parallax added 4,200 submitted vertices, about 0.66%, with five fewer ranges and the same 133 calls. The [143-frame replay](performance.json) uses a [test host and 15 bots](observatory.json.gz). With multi-draw off and on, the same actors, colours and depth masks were reproduced across three settings. [Eight decoded Canvas draws](baffle-repeat.json) took 20.2–24.7 ms here.
- Across all 24 maps, [144 crossing traversals](crossings.json), [286 route comparisons](paths.json), the [2,368 bot trips and 31 rooms](races.json), [phone](tour-320.json) and [desktop](tour-1120.json) tours passed. [Ambient sound and footsteps](audio.json) default to off and remember individual settings.

## Rime Ferry and Kestrel Cableway

On Rime Ferry we removed three faces enclosed in the end posts and crossbar. Larger grouping changes altered close images and were rejected. The [selected change](boom-cost.json) saves 288 submitted vertices on both paths across 20 views. All 112 photo pairs, 1,536 opening masks and 864 moving views matched.

In the [wounded bot trial](retreat.json), cyan 7 initially found no nearby cover against amber 5. It followed patrol, lost sight after 8 or 11 ticks, selected cover at tick 63 and took a hit at tick 106. It kept moving on both walks. Only one assignment reached a held cover goal within the observation window. In [24 matched room pairs](boom-rooms.json), standard rooms had identical bot hit counts and first impact times. With those two seats assigned, seven pairs had fewer impacts and five tied. These tests concern the preceding change from Winch to Boom.

**Next, test the common line on Kestrel.** [Twelve of 136 offset shots](kestrel.json) hit cyan 1, although direct centre shots missed. Moving that player exposed cyan 2 to four opponents in [all three trials](kestrel-trial.json). The starts remain unchanged. Recheck the entire occupied roster, including intervening players, when trying protection along this line.

[Reproduce the main checks](../../../../context/TECHNICAL.md#baffle-checks) · [Previous release](../boom/README.md)
