# Bridgeview · raised crossings on touch screens

At 320×568 the forward crossing picture gained 66–133 pixels of height in each of the 24 sectors. Its median height rose from 69 to 202 pixels. Across both directions the median rose from 88 to 202 pixels with the journal closed. The journal still leaves a 62-pixel-high picture in many of the smallest portrait views.

[The gallery manifest](manifest.json) pairs the unmodified 320×568 forward views. [Measurements](measurements.json) record both directions, dimensions, controls, status and photo hashes.

| Test scene | Chartfold | Bridgeview |
|---|---|---|
| Breakwater, forward, 320×568 | [69 px picture](before-breakwater.jpg) | [186 px picture](after-breakwater.jpg) |
| Breakwater, forward, 568×320 | [Arrows below the screen](examples/before-webgl-breakwater-forward-568-closed.jpg) | [Arrows and crossing visible](examples/after-webgl-breakwater-forward-568-closed.jpg) |
| Opal Viaduct, open journal, 320×568 | [Atlas and filter hidden](examples/before-webgl-opal-viaduct-forward-320-journal.jpg) | [Both targets in reach](examples/after-webgl-opal-viaduct-forward-320-journal.jpg) |
| Opal Viaduct, open journal, 568×320 | [Picture below the screen](examples/before-webgl-opal-viaduct-forward-568-journal.jpg) | [Journal beside the crossing](examples/after-webgl-opal-viaduct-forward-568-journal.jpg) |
| Frostwheel, reverse, 568×320 | [Before](examples/before-webgl-frostwheel-reverse-568-closed.jpg) | [After](examples/after-webgl-frostwheel-reverse-568-closed.jpg) |

## Results

The main WebGL run visited the second front-line stop in all 24 sectors from both directions. It opened and closed the journal in portrait and landscape at 320×568, 360×640, 390×844 and 420×900. The 768 views per build cover the same 13,792 button and selector observations. The list of controls, clues and camera poses matched across builds.

| WebGL views | Chartfold | Bridgeview |
|---|---:|---:|
| Passed every check | 384 | 768 |
| Panel overflow | 195 | 0 |
| At least one control centre missed | 196 | 0 |
| A control measured under 44 px | 384 | 0 |
| Canvas extended beyond the screen | 188 | 0 |
| Movement hint missed | 192 | 0 |

The largest panel overflow was 226 pixels on Chartfold. The smallest measured button or selector grew from 38 to 44 pixels. Checks include both dimensions rounded to the nearest CSS pixel, centre hit tests, viewport bounds, text overflow, visible clue lines, canvas centre and scroll offsets. Journal entries inside the scrolling list are excluded from fixed control checks.

The Canvas fallback repeated all 160 views in Breakwater, Opal Viaduct, Frostwheel, Switchyard and Cloudbell Conservatory. All passed. A further 290 observations across the renderers checked the restored view, 2× zoom, rotation while magnified, 1× return, turning back and advancing to the next stop. Bridgeview also passed 240 additional landscape views in six sectors at ten sizes, including 512×320 and both sides of the 699/700-pixel layout boundary.

## Touch and photo checks

Each build downloaded 116 crossing postcards in the main and fallback runs, covering both directions and both zooms at 320×568. An additional six landscape runs used screen coordinates in Breakwater, Opal Viaduct and Switchyard across WebGL and Canvas. All 48 recorded Bridgeview targets were directly tappable. The runs selected all six filters, checked the [landscape photo](examples/after-actions-webgl-breakwater-wide.jpg), rotated to [portrait](examples/after-actions-webgl-breakwater-tall.jpg), pinned, exported and removed it. They also held and released the forward arrow, checked that motion stopped, then turned back to the original camera.

Every saved PNG contained its own live canvas pixels and the expected caption and dimensions. Each of the six pinned downloads matched the original file byte for byte. The tests used Chrome touch emulation and reduced motion. Physical phones, larger system fonts and other browsers remain outside these measurements.

## Repeat

From the repository root, use Python with Playwright, Pillow and Chrome. Set PYTHONPATH to the browser tools directory when using a local installation. Chartfold defaults to port 5081 and Bridgeview to 7306. The drivers accept `--url`. Raw recordings stay under `.local-check/bridgeview-touch`.

```powershell
foreach ($side in 'before','after') {
    python -B -X utf8 game/qa/bridgeview_touch.py $side
    if ($LASTEXITCODE -ne 0) { throw 'WebGL failed' }
    python -B -X utf8 game/qa/bridgeview_touch.py $side --mode canvas --sectors harbor opal-viaduct montreal cloudbell-conservatory depot
    if ($LASTEXITCODE -ne 0) { throw 'Canvas failed' }
    python -B -X utf8 game/qa/bridgeview_touch_actions.py $side
    if ($LASTEXITCODE -ne 0) { throw 'Touch actions failed' }
}
python -B -X utf8 game/qa/bridgeview_touch_edges.py
if ($LASTEXITCODE -ne 0) { throw 'Landscape sizes failed' }
python -B -X utf8 game/qa/bridgeview_touch_report.py seal
```

Sealing compares the raw captures and rebuilds the gallery. Use `python -B -X utf8 game/qa/bridgeview_touch_report.py verify` to check the archived counts, dimensions and photo hashes offline.
