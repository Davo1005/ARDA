# Homewake · Saffron Tideworks

[Open the offline harbour](index.html) · [Watch the 194-frame crossing](film/homewake.webp) · [View the postcard](story/webgl-1120-motion-home.png) · [Play locally](http://127.0.0.1:5081/?world=saffron-tideworks)

The medics have the case. The two white bands on its lid tell them how to signal the lighthouse. At night the shutter lifts and the patrol follows the brightest light on the water.

| Delivery before this release | The clinic signals at night | The boat reaches the lighthouse |
| --- | --- | --- |
| ![Red case with two white bands](film/before-delivered.webp) | ![Three telegraph switches under the clinic](film/signal.webp) | ![Skiff under the lighthouse beam](film/home.webp) |

## Bring the skiff back

1. Open **Skip trailer → Explore world → Deliver case**. Choose **Middle → Shutter → Sail**. Save **Clinic dock** if you want the daytime picture.
2. Choose **Signal**. Match the two white bands on the case. Touch the middle switch, choose **Two** or press **2**. The medics flash the lamp twice and the lighthouse answers. The shutter rises.
3. Touch the lamp at the bow, press **1** or choose **Go dark**. The hull turns, the cabin goes dark and a trail of turquoise foam curls behind the boat. Save **Home port** by the lighthouse.
4. Try **Sail** with the lamp on to see [the scanner catch the boat](film/exposed.webp). **Retry** returns to the lamp. At home, **Replay** repeats the crossing, **Signal** returns to the switches and **Again** returns to the case selection. **Return to start** restores the original camera and zoom.

There is no time limit. Reduced motion shows each settled position immediately. The lamp, windows and rails turn with the hull. The optional scene stays out of active rounds. The [daytime delivery](film/after-delivered.webp) and five other original views match Underleaf. The [recording](film/film.json) verifies finite geometry and active-match isolation at 286 poses. The [six playthroughs](story/tour.json) cover both entry paths, keyboard, pointer, emulated touch, two zooms, WebGL, Canvas, wrong signals and recovery. All six downloaded cards match their source frames.

## What the intervening player changes

Select **Տեսադաշտը** in the [offline comparison](index.html). Leave the distance at **+35 cm** and switch between standing and crouching. The left image shows all 16 players. The right repeats the scene without A5. Change the observer to **C5 → A7** to see who receives the returning shot.

![Standing and crouched views from either side of A5](sight/detail.webp)

At 1× without smoothing, A5 hides C5 from standing teammate A7. Removing A5 reveals 21 body pixels. Crouching reveals those same 21 pixels with A5 still present. A7 can hit C5 in both stances. In the reverse view C5 sees A7, yet A5 takes the shot. At 0 cm removing A5 does not reveal either body. [The visual report](sight/README.md) covers 128 paired pictures and 1,876 edge views per release.

At the two lockers, 374 forward and 190 reverse shots meet gameplay cover where the sampled line misses the visible surface. The server blocked all 564 in both builds. [Room and geometry results](edges/README.md) show the affected intervals, 6,874 open lines and the 34 C8 controls.

## Separate Salt Archive comparison

[Compare six repetitions at each timestamp](timing/index.html) for Frond and Drawell. The [table and raw samples](timing/README.md) include both same-build controls and the reversed order.

## Release checks

* [Both teams, bots, visibility, camera routes and audio](checks/README.md) cover 24 worlds, 22 walks and a 143-frame match replay. The 16 image checkpoints match. Inspection p95 moved from 9.0 to 8.8 ms and replay p95 from 1.7 to 1.5 ms.
* [The return animation](film/cost.json) took 7.6 ms at the median and 9.8 ms at p95 across 396 draws on desktop Chrome at 800 × 450, High, 2×. The samples include GPU completion and a one-pixel readback. Physical phones, screen latency and player recognition remain unmeasured.
* [Served files](release.json) · [Live runs](live.json) · [Offline viewer](viewer.json) · [Atlas](atlas.json) · [Repeat the checks](../../../../context/TECHNICAL.md#homewake-checks)
