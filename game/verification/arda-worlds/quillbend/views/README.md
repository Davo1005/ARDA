# Quillbend • Reading the turn

Leaving the workroom, look south in [the first turn](after/approach-s-1x.webp). The white quill and chevrons point right, toward the tram lane. On [the walk home](after/return-s-1x.webp), the gold quill points left to the workroom. Both turns lead west. The marks cross the relay’s red stamp. The [balcony fascia](after/fascia-s-2x.webp) repeats the feather above the lane.

## What the player sees

At the exact turn, **1× gives the full ground cue**. At 2× the standing camera crops it out and the crouched camera shows only part at the bottom of the frame. From farther back the standing camera can see it at 2× in both directions. See the [white approach](after/white-s-2x.webp) and [gold approach](after/gold-s-2x.webp). The upper fascia alone disappears in both crouched 1× turn views.

The table counts ground pixels where at least one RGB channel changes by 32 or more. The camera points horizontally. Ground marks lie below the midpoint of the image and the raised beam above it. The counts describe screen coverage. They do not establish that a person can recognize the emblem.

| Angle | Standing 1× | Crouched 1× | Standing 2× | Crouched 2× |
| --- | ---: | ---: | ---: | ---: |
| Workroom toward tram lane | 4,338 | 3,135 | 0 | 9,488 |
| Tram lane toward workroom | 4,431 | 3,186 | 0 | 9,671 |
| First southward frame at 60 Hz | 4,351 | 3,150 | 0 | 9,501 |

Of 52 matched views, 34 change. All 12 book exchange, streetcar and signal controls match completely. The camera at the print cabinet sees the new paint down the street to the right. The full-height central strips covering the registration mark match in all four images, 96 pixels wide at 1× and 192 at 2×. The first changed columns are 369 and 417 respectively, counting from zero.

The painted mesh adds 180 triangles on the existing beam and 478 on the paving. The 62,046 other prepared static triangles have the same SHA-256 digest in both builds. The paving ink lies above the stone and below world zero. Boots can meet the raised paint when the character is grounded on the paving. These empty-lane photographs do not measure actor visibility or shot eligibility.

## Reading the files

The [measurements](visibility.json) pair Imprint (ef3c98fd) with Quillbend (b8a91a20). Each stem in `views` has a lossless WebP in `before/` and `after/`. The suffixes `s` and `c` mean standing and crouched. Images use the real 640 × 360 WebGL Explore view at 4,500 ms, full environment detail, with small-screen smoothing disabled. Each comparison uses the same position and heading on both builds, including at the revised waypoint.

- `approach` and `return` look down the lane from opposite ends of the rail. `timed` repeats the 60 Hz guide sample at tick 1, X −13.945 and Z 20.2. Crouch is a matched posture check at this same position.
- `door` and `tram` look east from the kitchen and tram lane. `deck` and `fascia` look west from two distances. `white` and `gold` step back for a longer view along the lane.
- `exchange`, `cabinet`, `streetcar` and `signal` check previously established landmarks.
- `editions` records camera coordinates in metres, yaw in radians, image hashes and the retained geometry digest. `changes` counts every changed pixel, the subset meeting the 32-level criterion, and the bounding rectangle in image coordinates with exclusive right and bottom edges. The two halves are recorded separately.

## Reproduce

With the two published builds served locally, run from the repository root using Python, Pillow, Playwright and Chrome.

```powershell
python game/qa/quillbend_views.py http://127.0.0.1:5081 http://127.0.0.1:7012 .local-check/quillbend-replay
```

The check validates walking clearance, matching camera metadata, lossless decoding, unchanged control regions and visible street paint in the six primary 1× views. Exact counts and image hashes may vary with graphics drivers and the WebP encoder.
