# Chartfold · atlas arrivals with a saved postcard

On the 320×568 touch screen, every atlas arrival now shows the retained picture, pin and confirmation without scrolling. The journal grew from 58–111 to 155–171 pixels high. The previous version clipped the pin in all 24 sectors and hid its centre in 21. The new layout leaves 5 pixels of clearance for the picture, pin and confirmation in every sector at this size.

[The gallery](manifest.json) pairs 24 Moorleaf and Chartfold arrivals. These are untouched 320×568 captures of the game, including any existing names in the interface. [Measurements](measurements.json) include per-sector heights, camera frame dimensions, clearances, per-size counts, extra trips and photo hashes.

| Arrival | Moorleaf | Chartfold |
|---|---|---|
| Switchyard, 320×568 | [91 px journal](before-switchyard.jpg) | [170 px journal](after-switchyard.jpg) |
| Opal Viaduct, 320×568 | [Two destination buttons](before-opal-viaduct.jpg) | [Both names and confirmation visible](after-opal-viaduct.jpg) |
| Kiln Arcade, 568×320 | [Arrows out of view](trips/before-kiln-arcade-rotated.jpg) | [Arrows under the picture](trips/after-kiln-arcade-rotated.jpg) |
| Reedline Conservatory, 568×320 | [Long return label](trips/before-reedline-568.jpg) | [Journal beside the view](trips/after-reedline-568.jpg) |

## Tests

The front-line run pinned a Water tug photo in Breakwater, visited the other 23 sectors through the atlas and returned after each one. A Last tram photo from Switchyard covered the arrival in Breakwater. The run used 320×568, 360×640, 390×844, 420×900 and each rotation. A separate pass used widths of 699 and 700 at heights of 320, 360 and 390 to exercise the layout boundary. These are 336 open-journal views on each build.

| Front-line checks | Moorleaf | Chartfold |
|---|---:|---:|
| Pin clipped | 200 | 0 |
| Pin centre missed | 173 | 0 |
| Picture clipped | 202 | 0 |
| Confirmation clipped | 235 | 0 |
| Panel overflow | 147 | 0 |
| Movement hint missed | 129 | 0 |
| All checks passed | 101 | 336 |

A separate 336 checks on Chartfold closed the journal and repeated the same sizes. All passed for the arrival clue, motion hint, visible toolbar targets and panel fit. Coordinates, stance, zoom and heading matched across rotations. After returning, the camera and original clue matched the departure and the atlas layout marker cleared.

Four extra trips ran in WebGL and Canvas. They crossed in both directions between Cloudbell Conservatory and Reedline Conservatory, visited Frostwheel's crew from Saffron Tideworks, and visited Breakwater's machine viewpoint from Switchyard. All 64 retained views passed, up from 28. The checks also selected six journal filters, removed and pinned the original again, changed magnification, [saved a second photo](trips/after-reedline-new.jpg), exported both pinned images and removed them. The left arrow changed the heading and stopped on release. Each return restored the initial camera and clue.

## Method and limits

The probe uses Chrome touch emulation with reduced motion. It checks each journal control against the journal bounds with half a pixel of rounding tolerance. It also hit-tests nine points on the picture, pin, atlas and filter. It reads the confirmation text and checks that its box fits. The smallest observed clearance for a pin or confirmation on Chartfold was 2.61 pixels across the 400 paired views. The pin is already disabled on arrival because the picture is pinned. The extra trips remove it to test pinning with a real screen tap.

After rotating back to 320×568 the front-line run tapped the picture centre when exposed. That yielded six exports on Moorleaf and 48 on Chartfold. Extra trips made 24 exports on each build, with ordinary journal scrolling allowed for the saved list. Every export matched its own saved PNG bytes. The tests cover these browser sizes and routes. Hardware keyboards, physical phones, other browser engines and larger system fonts were outside this run.

## Repeat

From the repository root, use Python with Playwright, Pillow and Chrome. Set PYTHONPATH to the local browser tools directory if needed. The scripts default to Moorleaf on port 5081 and Chartfold on 7305. Each browser command accepts `--url`. Scratch files stay under `.local-check/chartfold-pin`.

```powershell
foreach ($side in 'before','after') {
    python -B -X utf8 game/qa/chartfold_pin.py $side
    if ($LASTEXITCODE -ne 0) { throw 'Arrival check failed' }
    python -B -X utf8 game/qa/chartfold_pin.py $side --boundary
    if ($LASTEXITCODE -ne 0) { throw 'Boundary check failed' }
    python -B -X utf8 game/qa/chartfold_pin_trip.py $side
    if ($LASTEXITCODE -ne 0) { throw 'Trip check failed' }
}
python -B -X utf8 game/qa/chartfold_pin_report.py seal
```

Sealing compares the raw captures and replaces the gallery. Use `python -B -X utf8 game/qa/chartfold_pin_report.py verify` to check the archived totals, manifest, image dimensions and hashes offline.
