# Drydock · rain at the seven doors of Spindle Quay

The [comparison](comparison.json) covers 1,352 pairs of Icebound and Drydock views. Every pose was rendered in WebGL and Canvas at 360 × 204 and 800 × 450 with Chrome via Playwright. The archived [Breakwater A2 photograph](../../breakwater/views/comparison.json) supplies the crouched observer at (17.58, 3.20, 16.78), the moving Fitter in slot 19 and the 16,618 ms rendering time. The actor’s feet and heading also match [step 306](../../breakwater/traces/after.json.gz).

## Findings

Across the seven entries the test points 60 cm outside looking in give a dry view. From 90 cm inside looking out, rain appears through each opening. The exterior controls draw no rain at low detail, with reduced motion, through the weapon scope or at 2× Explore zoom. High and balanced settings leave the unobstructed weather intact.

| Breakwater A2 step 306 | Icebound | Drydock | Icebound during play | Drydock during play |
| --- | ---: | ---: | ---: | ---: |
| 360 × 204 WebGL | 378 | 0 | 353 | 0 |
| 360 × 204 Canvas | 344 | 0 | 335 | 0 |
| 800 × 450 WebGL | 678 | 0 | 661 | 0 |
| 800 × 450 Canvas | 676 | 0 | 659 | 0 |

Counts are RGB pixels changed by rain over the finished image. The ordinary exterior rain pass submitted 47 strokes at this angle in Icebound. All differences in the archived camera view project through the east kitchen door.

The intermediate build left 771 rain pixels over a nearby indoor figure across 24 exposures. The final foreground mask reduced this to zero, retaining 519 rain pixels elsewhere through the opening. In the other 24 exposures the opponent stood in the rain outside. All 2,885 exterior rain pixels, including the 152 on that opponent’s footprint, remained exactly as on the intermediate build. All 48 frames matched Icebound when drawing without rain. The mask conservatively protects a region around a person, so some empty space near a shoulder can also be dry.

Every dry frame digest matched across the two builds. Of the 1,304 main comparisons, 620 had a visible weather change. None of the clear central sample windows (20% of frame width by 30% of height) contained a changed pixel. Across the 136 incoming bridge exposures the number of rain pixels dropped from 37,332 to 9,708. On the reverse views it increased from 23,698 to 58,962 as the observer faced the wet yard. The 288 stair exposures were dry except when A2 at step 350 and C4 at step 646 turned towards the upper window. Their 142 new rain pixels all project through the window.

Across 48 stationary **interior** views, 8,702 of 8,704 changed pixel centres passed the strict open-rectangle test. Both exclusions occurred at the produce counter looking towards the south door at 800 × 450, one in each engine. A separate [sill replay](sill.json.gz) found one exclusion per engine at zero-based (196, 367), with maximum channel change 1 and lateral offset 1.899333 m. The centre of that pixel is exactly on the sill. Eye height 1.33 m, focal length 562.5 px and distance 5.25 m project the floor to row 367.5. The independent capture changed 317 pixels in each engine, versus 295 each in the full sweep. The exact pixel coordinates and intensity are observations of the isolated capture. The strict count above keeps both full-sweep exclusions.

## What was measured

The probe renders the same scene twice at a fixed instant. A temporary wrapper on the output context suppresses only the `#dcf5ff` airborne stroke during the dry pass. The second pass draws normally, including the held equipment during active play. Each result stores both final RGBA digests. `rain.pixels` counts locations with any changed RGB channel. `streaks` counts path segments submitted before clipping. A submitted stroke can have zero visible pixels. `strong` uses a 32-level threshold on any one channel.

For each changed pixel, `through` tests a ray from the eye through the pixel centre against the physical rectangle of the named portal. This independent calculation uses the normal game lens. The threshold sweeps refer to the **near** doorway, so a camera that has already crossed it can see rain through a different exit. Only the dedicated room, window and stair controls are intended to identify a particular distant exit. This test cannot establish that every distant view is free of foreground occlusion.

Each renderer and size has 326 main comparisons.

* Eight views place A2 or C4 at the two recorded east corners. They use the archived observer and then enable active play with the held device.
* Fourteen settings controls pair the threshold with an unobstructed exterior. They cover high, balanced, low, a scoped weapon, magnified Explore, small-screen smoothing and the browser’s reduced-motion preference.
* The 150 entrance views are controlled camera sweeps at 50 ms sample intervals. At every door a standing Cyan camera looks in and a crouched Amber camera looks out. Signed offsets in the record names are centimetres from the wall face, positive indoors. The west repair loft’s short landing limits its outside samples.
* Fourteen stationary cameras look through both levels of the east building, the ice house, market, west repair loft and upper window from the yard. The 140 active bridge and stair views replay recorded A2 and C4 movement with the game's interpolated eye position. The reverse views play those positions in reverse with yaw turned by π. The reversed route is a controlled camera test.

The additional twelve comparisons per renderer and size use both teams and three animation times. Each observer stands or crouches inside the kitchen facing west. An upright opponent occupies either the kitchen side at x = 18.88 or the bridge at x = 16.82. The actor footprint includes equipment and any shadow. It comes from the difference between a dry occupied frame and the dry empty room. `rain.overlap` counts final rain pixels coincident with that footprint.

## Reproduce

From the repository root, use Python 3 with Playwright, Chrome and Pillow. Set the URLs to local copies of the two publications. Each capture reads the map from the running game. It makes no network requests to game rooms. The optional intermediate build is preserved in `pilot-people.json.gz`, so repeating the public builds does not need a pilot server.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$q = 'game/qa/drydock_rain.py'
$out = '.local-check/drydock-rain'
python -B $q before --url http://127.0.0.1:5081 --out $out
python -B $q after --url http://127.0.0.1:7241 --out $out
python -B $q compare --out $out
python -B $q verify
```

The final command checks the archived data offline. The exact pixel counts can depend on the graphics driver, the Chrome build and the order in which a canvas switches to software readback. The paired dry and wet comparisons run in the same order for both releases.
