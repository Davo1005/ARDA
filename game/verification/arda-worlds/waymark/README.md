# Waymark · The red thread

[Play the photographic story](index.html) · [Watch the window](index.html#reply) · [Compare the gate](index.html#inspect) · [24 destinations](index.html#routes)

In [Rosevault](http://127.0.0.1:5081/?world=yerevan), skip the trailer and choose **Explore world → Follow thread**. A machine has separated a family. The porters leave a needle through the scanner eye, a scarf on Platform 02 and a child by the luggage. Watch the passenger wipe the glass and point to the shelter. The route also opens after the last reply in [Call train](../bellflower/index.html).

<details>
<summary>Clues and controls</summary>

Choose **Gold → Two → Train → Two → Star**. At the window **One** holds the gesture, **Replay** starts it again, and **Arch** continues. At the shelter **Eye** returns to the scanner for another clue. **Again** restarts the trail. **Return to start** restores the camera. All ten views allow walking. Reduced motion shows the passenger pointing through cleared glass.

</details>

## Reading the platform

Four small reliefs use 291 faces. The needle, porter, child and star share the silhouettes of existing cover. In Explore the scarf follows the moving torso. The collar, folded cloth and ten loose ends share the passenger’s original pose. [All 38 poses](gestures.json) still give the baseline passenger outside the trail. [Window frames](window/window.json) compare WebGL and Canvas at 15 times each, including the held ending and a clean replay.

[Trail](trail/waymark.json) and [train](story/bellflower.json) tests exercised 20 and 30 choices at each width. The last train screen initially wrapped the exit onto another line at 320 × 568. The final layout leaves at least 138 CSS pixels of scene height in both stories. Desktop Chrome emulated touch. Physical devices and hardware-specific frame rates remain untested.

## What the cover stops

Compare [Bellflower](https://github.com/Davo1005/ARDA/commit/7859eb71c4a0bdbc3e07610a9d6513955cc44f9d) with the [native measurements](native/waymark-navigation.json). Both builds use the same blocks and shot rules. The visible repair follows four thin edges. Each policy samples 55,376 segments across both team assignments. A segment can cross multiple panels. Some already hit another surface.

| Panel | Moving crossings missing the panel before | Held crossings missing it before | Remaining in either policy |
| --- | ---: | ---: | ---: |
| 86 | 150 | 146 | 0 |
| 88 | 22 | 22 | 0 |
| 92 | 24 | 24 | 0 |
| 93 | 152 | 152 | 0 |

Of those crossings, 86 moving and 82 held had no other surface. All 32,128 moving and 32,146 held clear segments stayed open. Panels 87 and 91 remain clean, as do the earlier repairs on 89 and 90. At post 93, C5/A3 clears by 19.5174 mm at tick 108 and enters by 0.3689 mm at [109](art/crop-webgl-ab-c5a3-c5-aim-109.jpg). C1/A4 clears by 12.4838 mm at 129 and enters by 5.9505 mm at [130](art/crop-webgl-ab-c1a4-c1-aim-130.jpg). The margins measure horizontal clearance.

At ticks 277–294 C2 and A8 miss one another under the reversed assignment. In a full room C2 can hit stationary A7 farther away. That line crosses the south face above 1.983 m, clear of the 1.85 m panel. The [54 extra views](motion/waymark-sight.json) of A7 retained the same mask. All 2,432 accepted damage commands per build agreed, including 480 focused on these panels.

## Visibility and motion

- [Art](art/waymark.json) has 138 comparisons and 16 detail crops per renderer. Each of 36 clear timed views retained its rival. Removing the new mesh from all 88 timed views per mode restored the old masks. A blocked torso line can still leave part of a character visible.
- [Movement](native/waymark-navigation.json) covers 1,312 camera and guide placements per build, 416 doorway returns, 96 shelter returns, 256 protected starts, 92,160 sight samples and four 90-second bot rooms. [Routes](paths.json) cover 286 paths and 196,788 matching frames. The matched races cover 3,456 runs per build.
- [Visibility](motion/waymark-sight.json) includes 4,344 paired comparisons. 1,067 actor masks changed, 688 lost some pixels and no previously visible actor disappeared. Some targets were already hidden by allies or outside the frame. Of 1,198 static controls, 610 were clear in both builds. Sixteen distinct gaps closed. Two also appear in the relay sample.
- [High replay](art-replay.json) compared 132 matched timestamps from a recorded room. Median and p95 frame times were 2.40 and 3.64 ms before, 2.20 and 3.64 ms after. The twelve pixel checks retained the actor IDs and masks. [Batching checks](performance.json) separately cover three quality levels. These are local measurements.
- [All 24 default stories](departures.json) opened and returned. [Both directions](tours.json) kept their original routes. The [touch](tour-320.json) and [desktop](tour-1120.json) runs each include 72 detour returns. The [audio checks](audio.json) cover silent defaults and saved settings.

[Reproduce the checks](../../../../context/TECHNICAL.md#waymark-checks) · [Resume on another computer](../../../../context/START-HERE.md)
