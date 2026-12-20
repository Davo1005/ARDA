# Latchmark · C7 and A8 at the ferry crossing

The first clear shot still occurs at step **321** when C7 follows the route and **322** when C7 waits at the deck entrance. Both directions and both mark assignments agree. C7 reaches the deck at step 187 and A8 at 405. The simulation runs at 60 Hz. The full native trajectories and both sets of 128 opening windows match between Chalkline and Latchmark.

[Comparison](comparison.json) · [Camera readings](frames.js) · [Channel photographs](../views/comparison.json) · [Chalkline replay](before-native.json.gz) · [Latchmark replay](after-native.json.gz)

## First shot

The distances below measure the horizontal margin of the centre line at the south edge of channel block 19. A positive margin clears the east corner. A negative one leaves the line inside the footprint. The server checks that footprint even when the line is above the water. Seeing the rival and having a clear shot are separate tests.

| Route and marks | Step 320 in mm | Step 321 in mm | Step 322 in mm |
|---|---:|---:|---:|
| Continuing AB | −497.397 | +29.678 | +673.761 |
| Continuing BA | −169.902 | +270.017 | +807.600 |
| Waiting AB | −671.357 | −97.594 | +603.154 |
| Waiting BA | −660.436 | −89.042 | +608.281 |

The [recorded poses](poses.json.gz) include all 20 original [Icewire](../../icewire/art/icewire.json) actor cameras, with the same observer, animation, clock and bearing. On 360 × 204 WebGL the following equipped rival pixel counts match in both releases.

| AB observer | Step 320 | Step 321 | Step 322 |
|---|---:|---:|---:|
| A8 watching C7 continue | 851 | 851 | 856 |
| C7 watching A8 while continuing | 797 | 787 | 844 |
| A8 watching C7 wait | 738 | 740 | 741 |
| C7 watching A8 while waiting | 675 | 657 | 717 |

In the viewer data, `ab-a8-aim-320` means AB, A8 observing, continuing route, step 320. The `parked` keys hold C7 at entry. Both use the game’s 20 Hz remote observations. The `native` control uses the exact continuing target position with the client gait. The signed margin is null once the segment no longer crosses the south edge.

## Coverage and limits

* Each publication replayed 12,526 movement positions for 32 paths. Each team reached the deck first in 64 of 128 assignments. The first shot follows first entry in 26 assignments. Both 38-leg patrols match between these builds. Compared with the older Icewire patrol, zero-based legs 10 and 27 already take two more steps each in Chalkline. The C7/A8 tracks and windows still match the original Icewire checks.
* All 4,872 client samples of floor material and height match. The first 3,248 repeat the Icewire native and interpolated continuing positions. Another 1,624 cover the waiting run.
* WebGL 800 × 450, WebGL 360 × 204 and Canvas 640 × 360 each cover both assignments, both directions and both routes at steps 0–405. The additional 92 native samples per renderer cover steps 310–332. Across all 10,020 comparisons, depth-mask hashes and counts of rival pixels distinguishable from the background match. Each renderer has 1,801 nonempty masks among 3,340 samples, including the native controls.
* On WebGL the paint slightly changes the summed RGB difference between the rival and the empty scene at steps 399–401, only for A8 watching C7 continue in BA. The largest relative change is 0.124%. The Canvas test measures depth and visible pixel counts only. The checks do not measure play on a physical phone.

[Chalkline focus](before-masks.json.gz) · [Latchmark focus](after-masks.json.gz) · [Remaining Chalkline samples](before-sweep.json.gz) · [Remaining Latchmark samples](after-sweep.json.gz)

## Choosing the rail position

The [trial archive](trials.json.gz) stores the five exact rail marking modules, source digests, mask changes from Chalkline and full replay digests. These are isolated page overrides against the baseline. Each variant uses the 276 focused views per renderer. The counts below measure changes to the target mask, including partial edge coverage. The final position matches the published asset and readings.

| Variant | Distance from centre in m | WebGL 800 | WebGL 360 | Canvas 640 |
|---|---:|---:|---:|---:|
| pilot | 3.74 | 70 | 70 | 68 |
| under | 3.55 | 4 | 4 | 4 |
| underb | 3.36 | 0 | 0 | 0 |
| bridge (published) | 2.52 | 0 | 0 | 0 |
| bridgeb | 1.56 | 0 | 0 | 0 |

At step 319 in the AB native control the first clamp reduced A8’s visible mask from 3,358 to 2,836 pixels on 800 × 450 WebGL. Moving the clamp inward resolves this overlap.

## Repeat

Use `python -B game/qa/latchmark_routes.py verify` offline with Python, Pillow and Playwright installed. The command rechecks native tracks and sight windows, reconstructs the five pilot records, verifies the viewer data and checks all recorded masks.

For a fresh run use .NET 10 and Chrome. Serve Chalkline on 5081 and Latchmark on 7249. Run the same script with `before`, `after`, `pilots`, then `compare`. Set `--publication` and `--url` to override local defaults. The `pilots` command restores the exact JavaScript into `.local-check/latchmark-routes/` and uses it only inside each test page. It leaves both publications unchanged.
