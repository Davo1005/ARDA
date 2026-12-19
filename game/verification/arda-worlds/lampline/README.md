# Lampline · Kestrel Cableway

Open the [photo album](index.html) or [interactive replay](step.html) in a local checkout. Keep `walks.js` and the photos beside the HTML files. The album starts with six camera positions at two zoom levels. Entries 13 through 36 compare the two approaches in all 24 worlds.

## The signal on the wire

At **Rescue gondola**, two brass shutters frame the transmitter’s three marks. Choose **Rescue watch** to look through the window. The passenger’s mitten holds a lamp with the same folded shutter. At **Rescue cases**, the only case with power repeats the stamp. At **Stalled car**, the AI survey lens has a seven-blade copper iris. Traces on both sides repeat the short, long, short signal. Choose **Return flash** to see the other side of the cabin.

[Rescue transmitter](lampline-crew-2.png) · [Hand lamp](lampline-watch-2.png) · [Survey lens](lampline-lens-2.png) · [Powered case](lampline-cases-2.png) · [Small screen](return-flash-320.jpg)

## First sight

In the [frame viewer](step.html#sight), switch between aiming at the opponent and looking along the route. Both destination assignments give these first sightings through tick 60.

| Observer | Aimed at the opponent | Facing along the route |
|---|---:|---:|
| Cyan 7 | Tick 3 | No body colour through tick 60 |
| Amber 6 | Tick 0 | Tick 27 |

The [server line](after-kestrel-contact.json) from torso to torso and the aimed pulse both clear the southeast corner on tick 7. At the east face of the screen the line crosses 28.909 mm inside the edge on tick 6 and 6.605 mm outside it on tick 7. The first clear interval ends on tick 39. Moving only Cyan opens the line at tick 7. Moving only Amber leaves it blocked through tick 60. These probes do not deal damage.

The [moving-player check](lampline-sight.json) compares 2,928 race observations and 2,316 equipment observations between Flaskline and Lampline. It measures body outlines and the pixels showing body colour separately. Both sets of positions stayed identical. Four samples near the gondola changed in contrast magnitude. The [76 photo pairs](photos.json) include walking directions with the rival outside the frame. Where available, the crops preserve the original pixels.

## Why the shorter walk takes longer

All 16 Cyan walks use the west ramp. All 16 Amber walks use the east ramp. In [128 trials](index.html#25), Cyan reached the deck first 56 times and Amber 72. Swapping marks reverses the winner for just two pairs, C2/A3 and C4/A5. The replay has buttons for each assignment. These are independent standing walks. The count measures access to the deck.

| Team medians | Cyan | Amber | Cyan minus Amber |
|---|---:|---:|---:|
| Approach | 8.683 s | 8.267 s | +0.417 s |
| Climb | 0.650 s | 0.717 s | −0.067 s |
| Total | 9.333 s | 8.983 s | +0.350 s |

The two middle arrivals on each team give the medians. Times are rounded independently. Cyan covers 5.011 m less, saving 0.835 s. Reduced movement input near waypoints costs an extra 1.144 s and steering adds 0.041 s. Predicting by distance alone gives 33 different winners. Including the measured input magnitudes predicts all 128. The [comparison](comparison.json) matches all 18,472 recorded samples from the [earlier](before-kestrel.json) and [current](after-kestrel.json) routes.

## Release checks

- [Doorways and patrols](kestrel-return.json) cover 32 returns, four standing or crouched circuits across both teams, two spawn checks and two 25-leg patrols. [Moving sight](sight.json) matches across 92,160 samples. [Damage controls](damage.json) report no new damaging samples. [Room observations](kestrel-rooms.json) cover two 90-second trials per mode in Classic and Gun Game.
- [Inspection images](lampline-views.json) retain the same four mesh bounds. All 72 WebGL and Canvas material checks passed. [Existing fixtures](fixtures/windbreak.json) retain the signal, passenger and cover. The [20 fixed views](views.json) submit 890,526 vertices, up 0.79% from 883,554, with 217 draws in each release.
- [First timing run](inspection-times.json) and [repeat](inspection-quiet.json) each measure 288 frames per release with readback. The 95th percentile went from 4.4 to 4.5 ms and from 6.8 to 6.4 ms. [Multi-draw timings](performance.json) compare two rendering paths in Lampline. The fixed views match pixel for pixel. Hardware and session load affect the times.
- [All 24 worlds](first-arrivals.json) retain 3,072 distinct opening trials across ten suites, 3,456 with repeats. [Movement](paths.json) matches on 196,788 frames along 286 paths. [Cover](retained/cover.json), [lighting](lighting.json), [fallback](fallback.json) and [sound settings](audio.json) passed. The background and footsteps start silent and follow the player’s saved choices.
- Both the [320 px](tour-320.json) and [1120 px](tour-1120.json) tours returned from all 72 detours with their camera and zoom restored. Small screens were emulated in desktop Chrome. Physical phone testing remains open.

[Repeat the checks](../../../../context/TECHNICAL.md#lampline-checks) · [Native runner](../../../qa/KestrelArrivals/README.md) · [Previous release](../flaskline/README.md)
