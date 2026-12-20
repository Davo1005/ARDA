# Rainfold · Rain Gardens

[Open the comparison gallery](art/index.html) · [Enter the local game](http://127.0.0.1:5081/?world=rain-gardens) · [Reproduce the checks](../../../../context/TECHNICAL.md#rainfold-checks)

In **Explore world**, choose **Find tray nine → Lens → Wall → Low**. The scanner shows eight green beds and a single amber gap at the bottom centre. The growers marked the corresponding cover with a drop. **Lift cloth** to find the surviving seedlings and a pink cosmos. **Lower cloth** or move away to restore the cover. Both sides of the rack work. The switch belongs to Explore. Matches always use the covered rack.

| Covered | Lifted |
|---|---|
| ![The rain seal and the brass edge](art/webgl-stitch-2x-after.webp) | ![The blossom and six sprouts under the lifted cloth](art/webgl-stitch-2x-lifted.webp) |

For a walking approach, select **Field journal → Sector atlas → Rain Gardens → AI → Visit view**. Walk to the greenhouse door at (8, 9.4), then west to (−1.32, 8.86). Turn towards the case. Follow its eastern aisle north to (−2.25, 13.6), then west to (−5.5, 13.95) for the other side. A straight shortcut from the scanner crosses cover.

## What changed from Glint

The nursery cart carries two cuttings, brass edging and water beads. The optical ring frames one amber gap. An early version grew flowers above the cart. They covered part of a crouching player in four close views. The cuttings now hang below the rail. Compare [the original sightline](motion/photos/before-webgl-chest-low.jpg) and [the final placement](motion/photos/after-webgl-chest-low.jpg).

- The [40 comparisons](art/rainfold.json) include eight lifted views. All eight restored the exact original pixels. The handwheel and eight working outlets retained all 24 checks across three detail settings. [The rack test](rack/rain.json) checked 56 photo pairs, 168 feature views and 108 actor masks. The green rows read 3, 3 and 2. The blank cell reads as one.
- The [keyboard and touch test](switch/switch.json) operated the cloth and left the stop at both zooms on WebGL and Canvas. The [story](tour/dewmark.json) passed 53 visits per screen size, including wrong turns and retries. [The atlas](atlas.json) retains all historical photographs. Three current Rain Gardens plates changed. The [72 pairs](atlas/checks.json) passed on desktop and in touch emulation.
- [Both renderers](motion/rainfold-sight.json) retained actor masks in all 2,240 paired views. Contrast varied in 30 WebGL and 29 Canvas views. Ten Canvas frames showed only a shadow in both builds. All 54,460 floor readings matched. [92,160 moving sight checks](sight.json) recorded no changes to exposure or position.

## Routes and playtests

The [scanner and tray route](native/after-rain-tray.json) passed 32 player circuits and 96 bot legs. The [earlier approaches](native/after-rain-return.json) retained 160 door round trips, 96 shelter round trips and 176 sight checks. The [four 90-second rooms](native/after-rain-rooms.json) recorded 41 bot-on-bot impacts. All three bots were active in each room.

[116,412 shots per build](native/damage.json) produced the same 1,608 damaging samples and victims. C4’s shots at A6 remain blocked with A3 present, with A3 removed and in a duel. The tightest tested chord still falls 0.776 mm inside the fifth planter.

**Open question.** The reverse angle A6 → C4 still allows 92 hits per uniform roster. [Dripline](../dripline/README.md) saw no recipient pixels in those views. The updated damage test establishes the hit results. The next check will isolate visibility for those exact shots and the six small-view A7 → C6 samples. Physical handset performance remains unmeasured.

## Shared checks

Across all 24 worlds, [2,368 bot visits](nav.json), [286 directed paths](paths.json), [both teams’ approaches](routes.json), [cover](retained/cover.json) and 3,456 opening races in ten suites passed. All 22 [guided walks](walks.json) kept their 76 stops. [Ambience and footsteps](audio.json) start silent and keep the player’s choices. The [release manifest](release.json) checks the local build. Rain Gardens is the only changed map revision.

The [16-seat replay](art-replay.json) on High at 800 × 450 preserved all actor IDs, depth masks and uncovered masks. Across three rounds the median held at 0.70 ms. The pooled p95 was 2.50 ms for Glint and 2.40 ms for Rainfold. Individual runs varied by more than this difference. The [static scene comparison](static.json) also passed across all 24 sectors.
