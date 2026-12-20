# Afterrain · Water for the ninth tray

In [Rain Gardens](http://127.0.0.1:5081/?world=rain-gardens), open **Explore world → Divert rain**. The AI panel shows one sealed outlet. Trace the amber cross to the pump, turn the wheel toward the arrow and send collected water to the growers. **Cross → Right → Water → Pink → Tray → Lift cloth** opens the hidden pocket.

| View | Rainfold | Afterrain |
|---|---|---|
| Hand pump | ![Gauge and wheel](story/pump-before.webp) | ![Lit windows on the full line](story/pump-after.webp) |
| Nursery rail | ![Awning under the survey sign](story/rail-before.webp) | ![Two streams watering the cosmos](story/rail-after.webp) |

These [paired photographs](story/tour.json) use identical cameras at 960 × 540. Only the second build runs the irrigation sequence. The copper risers and arrow stay on the map. The moving valve, jets and flowers appear during this Explore route. See the [first drops](story/webgl-1120-motion-spray.jpg), [open flowers](story/webgl-1120-motion-water.jpg) and [pocket](story/webgl-1120-motion-open.jpg) in the live interface.

All 18 choices passed in five runs, including venting, refilling, both incorrect guesses, replay and the return to the original camera. Chrome exercised keyboard and emulated touch at 1120 and 320 px, with WebGL and Canvas. The [reduced motion view](story/webgl-320-still-water.jpg) shows the final pose immediately. The [existing tray route](tour/dewmark.json) and [cloth switch](switch/switch.json) still work at both zooms. Physical phone timing and legibility remain untested.

## What hides the target

The [interactive gallery](art/index.html) reconstructs 116 pairs from the Rainfold baseline. Use the same sight with and without the target, then isolate the ally and shelter. [Rainfold](motion/before/afterrain-sight.json) and [Afterrain](motion/afterrain-sight.json) give identical visibility totals for both models. The [actual shot outcomes](native/damage.json) also agree for all 116,412 trials per build and all 1,608 damaging samples.

**A6 to C4.** In every one of 92 hits per uniform roster, A3 and the irrigation rack together hide C4. Removing A3 in the diagnostic render exposes C4 in all 92 cases for both models. The server skips allies when resolving a shot. All 92 [traced rays](native/after-rays.json) intersect the A3 mesh first. Beyond it, 38 Wayfinder rays intersect the body, four the equipment and 50 only the collision cylinder. For Fitter the counts are 40, four and 48. The reverse C4 to A6 shots remain blocked.

**A7 to C6.** All 40 damaging rays graze the 450 mm target radius outside the rendered avatar. The following counts measure how many views show any part of the recipient in the occupied scene. Canvas uses a 640 × 360 internal raster for the larger viewport.

| Recipient | WebGL 360 | Canvas 360 | WebGL 800 | Canvas 800 |
|---|---:|---:|---:|---:|
| Wayfinder | 34 / 40 | 28 / 40 | 40 / 40 | 40 / 40 |
| Fitter | 0 / 40 | 0 / 40 | 0 / 40 | 0 / 40 |

A diagnostic 10 mm trim at corner 17 restored six small WebGL views of Wayfinder and brought Canvas to 36. Fitter stayed hidden on WebGL. The trim would increase the gap between the drawn edge and the collision box. It was discarded. A Wayfinder sidestep at the sampled headings exposed C4 at −550 mm and C6 at +220 mm across all four stance pairs. The moving Fitter case remains open. These are frozen perspectives and sampled headings. They cannot predict a player's reaction time.

## Shared checks

- The [additional native replay](native/after-pulses.json) accepted 18,312 shots per build in full rooms, with A3 removed and in duels. All 64 corner trials returned within 2 mm. Both [tray approaches](native/trays.json), [doors and shelters](native/return.json) and [four bot rooms](native/rooms.json) passed. The bot rooms recorded 46 bot-on-bot impacts.
- [56 rack comparisons](rack/rain.json) cover both renderers. Four views changed at the plumbing. [92,160 directional samples](sight.json) showed no changes to exposure or positions.
- All 24 worlds retained [both approaches](routes.json), [cover](retained/cover.json), [2,368 bot visits](nav.json), [286 paths](paths.json) with 196,788 matching frames, and 3,456 opening races in ten suites. [22 guided walks](walks.json) kept their 76 stops. [24 story returns](departures.json) restored the camera. [Ambience and footsteps](audio.json) start silent and honor saved settings.
- The [atlas](atlas.json) still has 72 viewpoints with 144 photographs. The updated Rain Gardens revision is the sole map change. Its three archive views were recaptured and matched the published images byte for byte. [Both screen sizes](atlas/checks.json) passed.
- [Performance checks](art-replay.json) compare a 16-seat match on High at 800 × 450. The three-round run preserved actor IDs and visibility masks. The median frame time rose from 0.80 to 1.00 ms and the pooled 95th percentile rose from 2.50 to 2.74 ms. In a [five-round repeat](art-replay-repeat.json), both medians were 0.80 ms and the pooled 95th percentile rose from 2.20 to 3.23 ms. Taking the median at each matching timestamp first gave 1.35 and 1.40 ms at the 95th percentile. The long frames merit a separate profile. These are local replay timings. They exclude the Explore animation.

[Release manifest](release.json) · [Reproduction commands](../../../../context/TECHNICAL.md#afterrain-checks) · [Previous release](../rainfold/README.md)
