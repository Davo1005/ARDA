# Flaskline · Tideglass Works

Open the [before and after album](index.html) or the [interactive replay](step.html) from a local checkout. Keep the photos and `walks.js` beside the HTML. The first 12 album entries cover six views at two zooms. The next 24 show the crossings and opening times for every world.

## How the water got through

At **Half gate**, three sealed flasks sit in rope slings. The crossed ends of the centre knot are just below the gold drop. At **Gate fault**, the gripper holds a torn line and a brass tally stamped with the same drop. Choose **Half-raised gate** and zoom to find the matching sling on the float.

[The crew](flaskline-crew-2.png) · [The gripper](flaskline-machine-2.png) · [Under the gate](flaskline-gate-2.png) · [Touch view](sealed-flasks-320.jpg)

## Where Cyan loses time

All 32 walks use the north ramp of the 1.4 m bridge. The smaller 0.24 m channel platform is separate. On the [128 openings](index.html#19) Amber arrives first 72 times and Cyan 56. The same outcomes were measured before the artwork changed.

| Median by team | Cyan 6B and 4A | Amber 4B and 6A | Difference |
|---|---:|---:|---:|
| Before the ramp | 14.533 s | 12.925 s | +1.608 s |
| Climb | 0.733 s | 0.717 s | +0.017 s |
| Total | 15.267 s | 13.642 s | +1.625 s |

The rows follow the two middle arrivals per team, with independent rounding. Each of those Cyan walks has 17 consecutive waypoint links just 0.4 m long. Each Amber walk has eight. Steering starts reducing speed within 0.95 m of each target. That accounts for 1.496 s of the difference, while 0.684 m of extra travel accounts for 0.114 s and changes of heading account for 0.015 s. Removing walls and flattening slopes under the same inputs preserved all horizontal coordinates. Keep the current controller and entrances. [Timing breakdown](comparison.json) · [Full replay method](../../../qa/TideglassArrivals/README.md)

## First view past the wheel

[Compare the two cameras](step.html#sight) with both mark assignments. In centre-aimed views with 20 Hz remote updates, Cyan 2 sees some of Amber 6 at tick 0. Amber 6 first sees body colour at tick 9 on desktop and the smoothed phone view, or 10 with smoothing off at phone size.

The server’s line between both torsos passes 9.738 mm inside the barrier at tick 13 and clears it by 3.948 mm at tick 14, measured along Z at the west face. Sight and the aimed pulse agree. The first clear interval ends at tick 34 when Cyan heads for A and 36 when Cyan heads for B. Moving Amber alone clears the corner at tick 15. Moving Cyan alone leaves it blocked through tick 60. These are [controlled sight tests](after-tideglass-contact.json) without combat.

## What changed during review

The first sling shape covered part of the actor in 137 of 1,440 pump samples. The [corrected sling](pump-correction.json) sits inside the label. All 5,712 final [paired comparisons](flaskline-sight.json) retained the body outline and the locations of all visible body pixels. Twelve views of the north face changed integrated body contrast by less than 0.92%. The [gallery](photos.json) records the poses and original frames. The [inspection checks](flaskline-views.json) isolate each material at three detail levels in WebGL and Canvas.

- [Travel](after-tideglass.json) matched on all 27,054 samples. [The four stance and team circuits](tideglass-return.json), 32 door returns, both 41-leg patrols, [four rooms](tideglass-rooms.json) and [92,160 moving sight samples](sight.json) passed.
- All 24 worlds retained [286 walks and 196,788 frames](paths.json). The suites include [3,456 opening comparisons](first-arrivals.json), 3,072 distinct. All 72 detours returned at [320 px](tour-320.json) and [1120 px](tour-1120.json). [Ambience and steps](audio.json) start muted and retain independent player choices.
- In [20 fixed views](views.json) the draw count stayed at 175 and submitted vertices rose from 460,140 to 475,500. A [first run](inspection-times.json) at 800 × 450 High measured 3.10 → 3.05 ms median and 5.4 → 5.8 ms p95. The [repeat](inspection-quiet.json) measured 2.95 → 2.90 ms and 5.8 → 5.6 ms. Each used 288 samples per build including readback. The [batching test](performance.json) compares two modes in Flaskline. Phone sizes were emulated in desktop Chrome. Physical handset testing remains open.

[Reproduction](../../../../context/TECHNICAL.md#flaskline-checks) · [Previous release](../eastwind/README.md) · [Next at Kestrel Cableway](index.html#25)
