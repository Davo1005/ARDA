# Punchmark · The courier's transfer

[From the final tram stop](after/stop-s-1x.webp), the white bird carries the sunrise through two barred broadcast eyes. Four punched marks follow the primary feathers. Below the wing a route links the open book to the tram. The [west step](after/west-step-s-1x.webp) and [opposite pavement](after/east-step-s-2x.webp) show the complete ticket, including the perforated colour stub.

## Reading the pictures

At the final stop, 1× shows the swift and its punched wing. At 2× the upper and lower details do not fit in one view. Standing frames the wing and head. Crouching brings the route and colour stub into view. The complete outer plate fits in 22 of the 32 panel cameras, including both wider hero views linked above.

These are 48 paired 640 × 360 WebGL photographs from Quillbend (b8a91a20) and Punchmark (b101f661), captured at 4,500 ms. Every camera uses the same ground position and heading across builds. Full detail is on and small-screen smoothing is off. The game renders a normal Explore view with no added labels. Another 32 paired frames in the two `canvas/` directories cover the same eight panel angles through the software fallback. The camera has no pitch.

- `stop` looks east at the west plate from the last Book walk waypoint. `opposite` looks west from the same distance. `west-step` and `east-step` move farther away on their respective pavements.
- `west-north`, `west-south`, `east-north` and `east-south` approach along the tram from each end. `flag` turns toward the stop flag. `workshop` looks back toward the blind workshop. `exchange` and `cabinet` check the two book and print landmarks.
- Each stem ends in posture (`s` standing or `c` crouched) and magnification (`1x` or `2x`). Both values are set before drawing. The files are lossless WebP encodings checked against each captured RGB image.
- [visibility.json](visibility.json) stores camera coordinates, yaw in radians, file hashes and changes between the complete frames. `pixels` counts RGB differences and `strong` counts differences of at least 32 levels in any channel. `boundsLTRB` uses zero-based screen coordinates with the right and bottom excluded. The first eight tags also include an unclipped `outerLTRB` projection and a `fits` check for the old copper outline. This only measures framing. It does not test what a player can recognize.

### Light and depth checks

The table counts pixels with a colour change of at least 32 in any RGB channel between builds.

| Angle | WebGL | Canvas |
| --- | ---: | ---: |
| Final stop, standing 1× | 65,324 | 61,249 |
| Final stop, standing 2× | 162,551 | 144,404 |
| Final stop, crouched 1× | 77,442 | 75,323 |
| Final stop, crouched 2× | 199,403 | 198,429 |
| West pavement, standing 1× | 30,365 | 28,746 |
| East pavement, standing 2× | 32,637 | 34,092 |

All 32 WebGL panel views and their Canvas counterparts change inside the projected copper outline. Outside its two-pixel margin, seven WebGL views also show small changes, up to 4 channel levels. Canvas has no changes outside the margin. At the print cabinet, the other pavement changes in this release appear on the right in the distance. The central strip covering the register remains identical. The workshop and book exchange controls also match exactly.

For the 16 straight-on Canvas views the check reads inverse depth at the primary pixel centres at least 40 mm inside the original outline. The auxiliary antialiasing samples are excluded. Across 1,313,304 samples per build the old plate sits within 0.001 mm of the expected plane. The new relief measures 0.399 to 4.800 mm behind it. No sampled pixel extends in front of that plane or passes through the recessed backing.

## Panel geometry

Each new field has 164 faces and 741 triangles. The original outer corners stay at their former depths. Four bevels surround an opaque rectangle recessed by 4.8 mm. Projecting these five surfaces along the plate normal gives the old area of 664,000 mm² on each side. All ticket vertices are within the original plate envelope. The 460 remaining tram faces retain identical material IDs, winding and vertex coordinates. These photographs contain no actors. See the release evidence for shooting and actor checks.

## Reproduce

Run from the repository root with Python, Chrome, Pillow and Playwright, with both published builds served locally.

```powershell
python game/qa/punchmark_views.py http://127.0.0.1:5081 http://127.0.0.1:7026 .local-check/punchmark-replay
```

Graphics hardware, antialiasing and WebP encoder versions can affect the exact image hashes and counts.
