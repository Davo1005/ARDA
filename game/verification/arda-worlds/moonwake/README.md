# Moonwake · Reedline Conservatory

[Compare the same camera and play the flight](index.html) · [Before](story/before-bed.webp) · [After](story/after-bloom.webp) · [Recording](replay/flight.webp) · [Postcard](story/webgl-1120-motion-postcard.png)

Open the comparison from a local checkout. It works offline and starts with a still. The slider reveals the original portable bed. Pick a shutter position to see its effect or press **Դիտել** to play the recording. [Offline checks](album.json) used 320, 390 and 1120 px widths.

## Guide the moth

In [Reedline Conservatory](http://127.0.0.1:5081/?world=reedline-conservatory) skip the trailer, open **Explore world** and select **Guide moth**. The moth that the AI classified as a pest carries pollen for the growers. Two blue spots on its wings match one moonbell.

* **Fly** sends it into the [scanner](story/after-caught.webp). **Up** sends the beam into the [vault alarm](story/after-glare.webp).
* Choose **Down** to [direct the beam into the soil](story/after-shade.webp). Tap the flower with two blue spots, press **3** or select **Right**. A wrong flower lets you try again with the shutters still down.
* **Replay** repeats the flight. **Again** resets the shutters. **Return to start** restores the saved camera and magnification.

The original route is **Save a bloom → Notice → Pipe → Wings → Two → Bells → Vault → Light**. Both **Replay** and **Vault** remain beside the new invitation. The same crank, shelves, cuttings and sunset are visible below the hood. The unmodified [bed in this release](story/after-bed.webp) and the [previous one](story/before-bed.webp) have identical image hashes. In a match, or in Explore outside this story, the renderer skips the new faces.

## What was checked

[Six browser runs](story/tour.json) cover 156 states, both entrances, the scanner, both wrong flowers, drag cancellation, touch emulation, buttons, number keys, the numpad, both zooms, retries and returns. Three PNG downloads preserved the camera pixels and the **First pollen** caption. On a 320 × 568 viewport all six stages leave 186 CSS pixels for the scene. The first prototype left 119 at the shutters and put the expand control over the sensor. [WebGL](story/webgl-320-still-watch.jpg) · [Canvas](story/canvas-320-still-shade.jpg) · [Wide view](story/webgl-320-still-wide.jpg)

The [25 Hz recording](replay/replay.json) contains 151 distinct 960 × 540 frames. Every decoded RGB image matched the capture. Reduced motion lands on the final frame of each stage. There were 237 finite geometry samples, up to 1,418 transient faces, both loom positions and no new faces in the live round control.

[Rendering cost](replay/performance.json) on desktop Chrome, High at 360 × 204 with 2× zoom and smoothing off. Four passes alternated the order of the same 73 poses with and without the model. Each condition has 292 timed frames including a synchronous readback. Median cost rose from 1.1 to 2.1 ms and p95 from 3.9 to 7.9 ms. A physical handset, sustained heat and player recognition remain untested.

[Both teams and all 24 worlds](checks/README.md) retained access, cover, 2,368 bot visits, 22 guided walks and all 72 atlas viewpoints. On Reedline the 13,020 paired actor comparisons and the 16-seat recording preserved visibility. First launch keeps the background and footsteps silent. The two saved settings remain independent. [Checks](checks/regression.json) · [Release hashes](release.json) · [Reproduction](../../../../context/TECHNICAL.md#moonwake-checks)

## Local player check

Both player ports returned all 24 map revisions and the expected content for 1,103 files each. Only Reedline changed revision. [Four 320 px touch runs](controls.json) on those ports rechecked the shared flower, wing, well and cargo selection code after the update. Each run used the corresponding script in `game/qa` with `run(browser, url, scratch, 320)`. The 109 states cover Guide moth, Fold moth, Mark well and Deliver case. The report includes the temporary screenshot hashes.

## Cinder Library

[Step through the eight shots](cinder/index.html) · [Read the measurements](cinder/README.md)

The library test reproduced the same 368 native results on two builds. At a delay of three ticks the shelf hid C5’s body on all eight hits at aim 14. At the current position six showed body colour. Even with zero delay a standing C5 at tick 11 still disappeared in both shooter stances. Keep the existing timing, radius and cover while investigating those two cases.
