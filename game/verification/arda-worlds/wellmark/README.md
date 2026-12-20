# Wellmark · Salt Archive

Open [Salt Archive](http://127.0.0.1:5081/?world=salt-archive) and choose **Skip trailer → Explore world → Mark well**. A survey has erased the village well. Trace the rust channel from the houses, across the AI mark and past the paper fox. Tap one of the rings, choose a labelled button or press **1–3**.

| Gallery before the survey | Choose the well | Water reaches the village |
| --- | --- | --- |
| ![Original core section](story/before-room.webp) | ![Three possible sites](story/after-survey.webp) | ![The well feeds the village](story/after-water.webp) |

[Play the 3.8-second restoration](replay/village.webp) · [First dry site](replay/try-1.webp) · [Second dry site](replay/try-2.webp) · [Desktop postcard](story/webgl-1120-motion-postcard.png) · [Small-screen postcard](story/webgl-320-still-postcard.png)

The right-hand ring brings the water back. **Retry** clears a wrong mark. **Replay** shows the well rising again and **Again** restores the dry map. Reduced motion goes straight to the final state. The [lossless recording](replay/replay.json) preserves all 96 rendered frames, with extra time on the first and last. The animation uses the real 3D relief at the Core Gallery stop. The undecorated [room after the update](story/after-room.webp) is pixel-identical to the first picture when the sheet is closed.

The [nursery regression](nursery.json) covers the shared tap and number controls in Rain Gardens. The original **Find the well → Wall → Fox → Case → Three → Rust** still offers **Again** and **Band**. Select **Mark well** there to open the survey. **Return to start** restores the original camera and zoom from either entry. The [five browser runs](story/tour.json) checked 20 states each, both zooms, a cancelled drag, retries, keyboard, number pad, touch, mouse and saved frames. Recheck the [older story](original/brinefold.json), [walk](walk/walk.json) and [portrait walk](walk/portrait/walk.json) for the existing paths. Touch used desktop emulation.

## Movement

The [return paths](native/after-salt-returns.json) cover the drawer, dish and two bot patrols. The [paired routes](native/comparison.json) retain all 128 assignments, 23,366 samples, 109 split windows, six single-tick openings and both 49-leg bot patrols. The table shows C5 and A2 on the BA route at 60 Hz. A2 reaches the deck at tick 239. The normal stop carries A2 another 30 cm. Positive clearance means the torso line passes the east end of shelf 18.

| A2 input after tick 239 | First reopened tick | Clearance at that tick | A2's previous recipient in the full room |
| --- | ---: | ---: | --- |
| Keep moving | 268 | 18.61 mm | None |
| Release movement | 313 | 22.75 mm | C7 |
| Freeze the deck pose | 314 | 40.76 mm | C7 |

Each [previous](native/before-reopening.json) and [current](native/after-reopening.json) test uses 944 independent accepted shots across 236 snapshots. The builds agree. Adding the other players changes the result at 15 snapshots. Releasing movement leaves C7 in the path at 311–312 before the line opens to C5. The frozen control keeps C7 there at 310–313. The held and moving [visual samples](motion/wellmark-sight.json) measure visibility separately from room damage. At tick 268 compare [A2 moving](motion/photos/after-c5-a2-ba-c5-aim-268.png) with [A2 held](motion/photos/after-c5-a2-ba-c5-parked-268.png) from C5. The [held position at tick 314](motion/photos/after-c5-a2-ba-c5-parked-314.png) shows the reopened line. All 22,500 paired visibility checks and 13,108 floor samples agree across editions. The release-input trial uses native rooms only.

The [drawer comparison](fixtures/counterfoil.json) checks 88 frame pairs and 144 actor masks. Four [normal bot rooms](salt-rooms.json) cover both match modes.

## Performance

Desktop Chrome, WebGL at 800 × 450, both zoom levels. Each cell reports first / second p95 milliseconds through synchronous finish with one pixel read back. The inspection set covers wall, shutter, fox, drawer, platform and north stamp. The two wider sweeps turn past the drawer ends. The runs alternate the two builds in six-frame blocks. Repeat counts are one for the archive and same-build control and two for this release.

| Builds | Views | High | Balanced | Low |
| --- | --- | ---: | ---: | ---: |
| Vellum / Brinefold | Six stops | 5.7 / 6.7 | 6.9 / 8.8 | 4.4 / 4.8 |
| Vellum / Brinefold | Drawer ends | 7.1 / 7.8 | 7.8 / 7.7 | 3.6 / 4.4 |
| Brinefold / same build | Six stops | 7.5 / 7.4 | 8.3 / 7.9 | 4 / 4 |
| Brinefold / same build | Drawer ends | 7.4 / 7.4 | 5.4 / 5.4 | 3.8 / 3.7 |
| Sunshower / Wellmark | Six stops | 8.6 / 8.7 | 7.9 / 8 | 5.8 / 5.8 |
| Sunshower / Wellmark | Drawer ends | 7.5 / 7.7 | 7.8 / 7.2 | 6.1 / 6.2 |

[Archived builds](timings/archive.json.gz) · [Same-build control](timings/noop.json.gz) · [Older six-stop runner](timings/legacy.json.gz) · [Current release](timings.json)

The archived six stops reproduce Brinefold's longer tail. For the current release pair, the median change across paired blocks stayed at 0.00 ms for all six-stop sets. Across the drawer sweeps it ranged from -0.025 to +0.075 ms. Timing varies even when testing the same build twice. Wellmark retained all 72 reference frames and 48 actor masks. These cameras check the existing map outside the paper survey. Physical-phone timing remains open.

The [16-seat match replay](art-replay.json) uses three passes on High. Median CPU wall time was 1.1 / 1.0 ms, with p95 2.59 / 2.6 ms. Matching timestamps had a median change of -0.1 ms. Actor IDs, visible and hidden masks and sampled world pixels stayed identical. This measurement does not include the optional Explore animation.

## Release

[Server and asset hashes](release.json) · [Atlas](atlas.json) · [Desktop atlas](atlas/1120-salt-archive-machine.jpg) · [Portrait atlas](atlas/320-salt-archive-machine.jpg) · [Reproduction steps](../../../../context/TECHNICAL.md#wellmark-checks)

Sunshower (`173b4335`) provides the baseline. Only Salt Archive changed revision, from `08d927c7` to `36116d4b`. Both sides retain [cover](retained/cover.json), [routes](routes.json), [2,368 bot visits](nav.json), [286 directed walks with 196,788 matching frames](paths.json) and [24 story returns](departures.json). The ten opening suites cover 3,456 races. [Lighting](lighting.json), [static views](static.json) and [92,160 sight samples](sight.json) passed. [Sound](audio.json) retains independent preferences with the bed and footsteps off by default.
