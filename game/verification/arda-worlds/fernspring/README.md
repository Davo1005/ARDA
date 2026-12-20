# Fernspring · Cloudbell Conservatory

[Compare the old and new vent](index.html) · [Watch the mechanism](replay/unfurl.webp) · [Open the postcard](story/webgl-1120-motion-postcard.png) · [Inspect the return route](route.html)

## Pump air

Skip the trailer in [Cloudbell Conservatory](http://127.0.0.1:5081/?world=cloudbell-conservatory) and select **Explore world → Pump air**. The growers have connected a set of bellows to the three-spoke wheel. The AI clamp releases only at the gold mark.

1. Tap the pump on the left three times, use **Pump** or press **1**. The needle points to III and three chambers light up.
2. Tap the central wheel, choose **Lock** or press **2**. The mechanism lifts the clamp, fern tips unfurl and a butterfly rides the warm air.
3. If the needle overshoots, tap the dial on the right, use **Bleed** or press **3** to lower it. A low reading points back to the pump.

**Replay** repeats the opening. **Again** resets the pump. **Return to start** restores the original view and zoom. The older route is **Free the vent → Wall → Gate → Two → Dials → Blue → Wheel → Three → Wind**. Both **Vent** and **Again** remain at First flight.

[Before](story/before-wheel.webp) and [after with the mechanism inactive](story/after-wheel.webp) have identical image hashes at the same camera. [Idle](story/after-idle.webp) · [Low](story/after-under.webp) · [On the mark](story/after-pump.webp) · [High](story/after-over.webp) · [Open](story/after-bloom.webp)

## Controls and rendering

[Six runs](story/tour.json) covered 150 states in desktop Chrome with WebGL and Canvas. The 320 × 568 touch emulation left at least 186 CSS pixels for the model. Each run covered both entry paths and zoom levels, dragging without triggering a stroke, number keys, touch or mouse, button selection, pressure limits and a fast four-input burst. All three postcard downloads preserved the camera pixels. [Small display](story/webgl-320-still-gold.jpg) · [Fallback renderer](story/canvas-320-still-idle.jpg)

The [graph and animation test](replay/replay.json) reached all 17 states and checked all 50 transitions. Across 427 samples the extra model peaked at 1,081 faces. Live match controls returned the original geometry. All 168 decoded frames matched their captured RGB. Reduced motion showed the final pose at each stage.

[Desktop performance](replay/performance.json) uses the same 66 poses in four alternating passes at 360 × 204 High, 2× magnification, smoothing off. The original view took 2.75 ms median and 4.9 ms p95. The bellows and moving ferns brought that to 4.7 ms median and 9.3 ms p95. These 264 frames per condition include a synchronous one-pixel readback. A physical phone and sustained heat remain untested.

Both teams kept access to cover and ramps on 24 maps. The [regression report](checks/README.md) compares 2,368 bot visits, 22 walks and all 72 atlas viewpoints. At Cloudbell the 17,712 visibility comparisons, 92,160 directional probes and 16 match snapshots matched. Both editions started with ambience and footsteps silent and preserved the two saved settings.

After the local update, [51 steps](controls.json) on the player ports rechecked both the greenhouse controls and the nursery shutters at 320 px. Both ports returned the same [24 revisions and 1,104 verified files](release.json). Only Cloudbell changed revision.

## The cabinet by the arch

The [interactive diagram](route.html) replays actual Explore steps from both builds. Choose an approach and rate. Drag the slider to compare a single destination with a turn at (8, 3). The dashed circle follows the original keyboard controller. The solid circle takes the turn. Their radius is 45 cm. Movement uses the camera’s axes, so the same destination can produce a different path when the camera is rotated.

In the [two-build comparison](checks/README.md), both editions stalled on 36 of 360 eastbound headings at 30 Hz and 44 at 60 Hz. Returning from just past the arch stalled on four and sixteen headings. Returning from the exact centre of the opening stalled on none. A turn at (8, 3) worked on all 2,160 trials per build. Facing the goal directly also worked. These results concern the eight-direction test controller. The original collision boundary remains in place. A painted turn marker is queued.

[Offline album checks](album.json) · [Route controls at three widths](route-checks.json) · [World, bot, audio and renderer checks](checks/regression.json) · [Local release](release.json) · [Reproduce](../../../../context/TECHNICAL.md#fernspring-checks)

## Other cover tests

[Five edge treatments](edges/README.md) kept the 6,416 open segments clear. The recessed rail hid a previously visible crouching player at Saffron. Foil reached the sampled boundaries but offered little visible guidance at 1×. The live ties and shelf stitches remain. The original 374 Saffron and 36 Cinder gaps are sampled positions around the same edges.

[Standing C5 in Cinder Library](cinder/README.md) was still hidden by the shelf at tick 11 in the diagnostic with no display delay. The shot passed within the 450 mm radius. Only a fraction of one pixel of the sleeve and mantle cleared the upright. Tick 12 showed three body pixels with smoothing off and twelve with it on. The release preserves timing and damage.
