# Opal Viaduct · Broken span in Explore

The crew painted the split rail twice on the survey van. The upper mark follows the glass and the lower one sits beside the door badge. The new washers show most clearly in the [expanded view](after-crewExpanded-1120.jpg) and when [Find the kite](after-van-320.jpg) brings the camera down to the van.

On a 320 × 568 touch viewport the regular Crew detour still has only 71.16 CSS px for the view. Use [Expand at 2×](after-crewExpanded-320.jpg) for the clearest look there. The [private toolbar trials](../pocket/README.md) explore ways to recover some of that space.

## Follow the route

- From **Visit front line**, choose **Crew mark**. Compare the split rail, bootprints and arrow. Visit **Footpath chart**, then follow the sign back to the van. **Back to route** restores the front line. Cross to the machine and compare its predicted blue joint with the stranded car.
- **Find the kite** begins at the same van. Take Map, Gate and Kite. One sends the wrong ticket to the outer post. Retry and take Two. Over leads to the survey instead of the footpath. Return via Post and take Under, then Car. The [west wall](after-path-1120.jpg) marks the detour.
- **Light span** starts at the [opposite cabinet](after-scanner-1120.jpg). Turn, then take Cradle. Left catches the line. Retry, take Right and count the lamps. Three brings the [passengers beneath the scanner](after-lantern-1120.jpg).

Each publication ran in Chrome with keyboard at 1120 × 790 and emulated touch at 320 × 568. Per size, each run checked 40 visits covering all 20 Find the kite choices, 22 visits covering all 16 Light span choices and a 12-stop survey. Both included mistakes, retries, replay, the original viewpoint, close and reopen. The lamp sequence used reduced motion. The kite route repeated at manual 1× and included 25 short movement probes. The Crew detour also had a separate one-metre movement check.

All clues, world coordinates, zoom states and reported choices matched. No browser errors appeared. The [32 pairs of photographs](tour.json) are full-page viewport captures of the ordinary interface. No control stylesheet was applied to any gallery image.

## What changed on screen

In the desktop survey the van canvas previously reached y = 837.27 px on a 790 px tall screen. Its lower edge now sits at 711.20 px. The frame height adjusted from 630 to 503.94 CSS px. Both expanded cameras and the kite arrival retained their dimensions.

| Framing | Changed pixels at 1120 | Changed pixels at 320 | Unchanged centres at 320 |
|---|---:|---:|---:|
| Crew 1× | 431 | 16 | 4 / 8 |
| Expanded 1× | 697 | 85 | 8 / 8 |
| Crew 2× | 1,324 | 58 | 5 / 8 |
| Expanded 2× | 2,327 | 267 | 8 / 8 |
| Find the kite 2× | 1,592 | 152 | 8 / 8 |

The pixel check uses lossless crops of the live Explore canvas. Because two desktop views changed height, a separate control page applied the flexible frame rule to the old edition for those two pixel comparisons only. The archive keeps the old unmodified crops as well. The other eight comparisons use matching public canvas sizes directly.

All changes within the measured crops were inside the projected washer rectangles with a 1.5 px allowance for edge coverage. The ten projected bootprint samples remained identical in each comparison. All eight projected bolt centres stayed clear of overlaid controls. The centre colours were identical in all five desktop views. The narrow phone detour draws just 288 × 69 pixels. One lower washer has no separately changed pixel at 1×. Antialiasing mixes the rim into several centre samples at this scale. Expanding gives 306 × 452 drawing pixels on the same device. These samples cover the public approach to the van. They do not measure the other face, real phone performance or match visibility.

## Repeat

Use Python with Pillow for offline verification. Capture also needs Playwright, Chrome and two running local builds. From the repository root run the following commands, substituting the baseline and candidate URLs for the relevant publications.

```text
python -B game/qa/rivetmark_tour.py http://127.0.0.1:5081 .local-check/rivetmark-tour/story-before --baseline
python -B game/qa/rivetmark_tour.py http://127.0.0.1:7275 .local-check/rivetmark-tour/story-after
python -B game/qa/rivetmark_tour.py seal .local-check/rivetmark-tour
python -B game/qa/rivetmark_tour.py verify
```

The [driver](../../../../qa/rivetmark_tour.py) also supports a single live check with `live --url`, an output directory and optional `--touch`. This reruns the public route and compares the edition, views and pixel counts with the recorded candidate.
