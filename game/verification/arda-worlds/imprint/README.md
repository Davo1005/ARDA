# Imprint · The courier’s last copy

[Operate the press and compare C2’s turn offline](index.html) · [Watch the actual print](film/imprint.webp) · [Save the in-game postcard](story/webgl-1120-motion-proof.png) · [Visit Ink Junction locally](http://127.0.0.1:5081/?world=melbourne)

[![The sunbird leaving the relay](film/proof.webp)](film/choose.webp)

## Pull the handle

The AI holds the radio tower. The courier has a copy of the warning with the sun missing. At the cabinet each of the four coloured quarters should meet at the same point.

1. Choose **Skip trailer → Explore world → Find the bird**. Take **South face → Left sheet** or **North face → Right sheet**. The relay eye on the other sheet leads to a retry.
2. Choose **See mark → Three → On air**. The relay remains under AI control. **Replay** and **See the lane** retain their destinations. The new third choice is **Hand press**.
3. Tap the ink dishes or use the controls. The mint leaf and red eye give different clues. Choose the gold sun or press **3**, then pull the handle or press **1**. The cylinder rolls out and back, the jaws release and the sheet lifts. **Show** skips to the result. Reduced motion goes directly there.
4. Choose **Save postcard** to keep **Sunbird print**. **Again** repeats the stroke. **Ink** returns to the tray. **On air** takes you back to the broadcast. **Return to start** restores the camera and zoom even mid-stroke.

The [old stops](register.json) match across 66 visits, including the original manual zoom, both routes and mistakes. The [new story](story/tour.json) covers 136 states in WebGL and Canvas with emulated taps, pointer and keyboard controls. Three downloaded cards retained the exact captured scene and the expected caption. [Both local ports](live.json) also completed the story. The [offline page](viewer.json) uses rendered views and a local copy of the desktop PNG for offline downloads.

| At the cabinet | Print |
| --- | --- |
| [Before](film/before-bench.webp) | [Select a colour](film/choose.webp) |
| [Registration mark](film/after-mark.webp) | [Roller at mid-stroke](film/roller.webp) |
| [South poster](film/after-south.webp) and [north poster](film/after-north.webp) | [Lift](film/lift.webp) |

The [recording](film/film.json) retained 107 distinct frames after lossless decoding. All 288 sampled poses had finite geometry. No press faces appeared in the active match. The two builds matched at all six original cameras. [All 144 atlas plates](atlas.json) retain their hashes. The 4.2 s print uses the inspection camera, with the same finished frame in reduced motion.

## The van corner

[At 1.40 s in Clasp](walk/before-328.webp) · [At 1.40 s in Imprint](walk/after-328.webp) · [Native controls](routes/README.md)

A second team ping could send a bot across the corner of the van because it was close enough to its first cell to skip it. The controller now checks that first long segment from the actual starting position. If blocked, it takes a short step into the first cell before combining further steps. The player’s mark, movement settings and cover stay fixed.

In the 20 Hz westbound trial C2 crossed the same line at tick 328 instead of 354. The difference is 1.30 s. All three delayed crossings improved. The 11 clean ping cases retained their motion logs. The four affected legs on the 60 Hz circuit cleared without replanning. The [six paired views](walk/walk.json) reconstruct server positions using a fixed game camera, a standard Cyan rig and illustrative gait. The underlying controller logs contain the measured positions. The replay does not reconstruct the other players or their actions.

## Costs and remaining work

- The [press measurement](film/cost.json) collected four 106-frame runs on desktop Chrome at 800 × 450 High, 2×. Median and p95 time through WebGL completion and one-pixel readback were 12.5 and 13.9 ms, compared with 7.7 and 8.7 ms at the empty cabinet. No frame exceeded 40 ms. Physical phones remain untested.
- The [CPU probe](routes/README.md) measures planning plus the first steering call. The obstructed case increased from 19.01 to 50.35 µs with 4,320 additional bytes. The check runs on a new plan whose first cell is already within reach. Repeated planning under load needs a separate allocation check.
- [Both teams on 24 maps](checks/README.md) retained 2,368 route visits, 3,072 races, 150 cover positions, 22 walks and saved sound preferences. The opening ambience and footsteps remain silent by default.
- [Book walk](checks/README.md#book-walk-corner) can signal the turn before the rail ends. The keyboard and touch tests used an extra step east. A simulated 15 cm waypoint change cleared the sampled approaches. This remains an open guide change.

[Release identifiers](release.json) · [Repeat the checks](../../../../context/TECHNICAL.md#imprint-checks)
