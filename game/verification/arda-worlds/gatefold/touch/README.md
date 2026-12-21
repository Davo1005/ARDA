# Gatefold touch checks

The [gallery manifest](manifest.json) pairs all 24 Explore entries from Wayfinder and Gatefold R2. Each full-screen JPEG is the first 568 × 320 view after a touch on Explore in a fresh Chrome session. The [measurements](measurements.json) include camera positions, journal results, button dimensions, crew signs and photo digests.

| Passing views | Wayfinder | Gatefold R2 |
|---|---:|---:|
| WebGL entry, 24 sectors | 193 / 528 | 528 / 528 |
| Canvas fallback entry, five sectors | 41 / 110 | 110 / 110 |
| 2×, three route stops and return, both renderers | 87 / 145 | 145 / 145 |
| Entry with simulated screen insets | 72 / 288 | 288 / 288 |
| Pinned postcard at five sizes | 8 / 130 | 130 / 130 |

At 568 × 320 the closed journal leaves a 303 × 243 frame. The previous 502 × 62 strip lost the movement hint and 15 of the 24 sectors missed movement button centre taps. Opening the journal now leaves a frame 142–147 px high. All 24 landscape crew signs have distinct artwork and text. The script checks the sector name, illustration and text lines on arrival and return.

## What was tested

- Each entry rotates through 320 × 568, 360 × 640, 390 × 844 and 420 × 900 and their landscape counterparts, plus 512 × 320, 699 × 320 and 700 × 320. We repeat with the journal open. A pass requires visible titles, controls, hint and camera frame, no clipped buttons or centre misses, no overlapping control rectangles over 0.5 px in both axes, no outer scroll and targets at least 44 CSS px. Collection lists scroll independently.
- All 24 map revisions matched. Only the Frostwheel and Rime Ferry entry poses changed. Each run returned to its original camera after visiting the near stop, crossing and far stop. Every route stop matched across builds.
- Six Chrome safe area profiles included landscape side insets of 47 px and portrait top and bottom insets of 47 and 34 px. The test read the CSS environment values after applying each override and checked the usable rectangle. A preliminary build left long title line boxes up to 4 px past the top edge. R2 fits the [long portrait heading](examples/after-cloudbell-conservatory-closed-390.jpg) and [short landscape journal](examples/after-cloudbell-conservatory-open-568.jpg).
- Each sector saved, pinned, opened, re-exported and removed an entry photo. Frostwheel repeated the sequence at [near](examples/after-frostwheel-near-pinned.jpg) and [far](examples/after-frostwheel-far-pinned.jpg). Their confirmation text changed from 1 px outside to 1 px inside the journal at 512 × 320. Checks cover the actual text range, nine sample points on the status and visible controls, label, filter reset and focus return. The [Opal Viaduct portrait](examples/after-opal-viaduct-entry-tall.jpg) shows the confirmation at 320 × 568.
- PNG downloads matched the captured camera pixels, filename and footer. All 26 saved photos per build were re-exported with the same hashes as their originals. Seven sectors also saved from expanded view in both orientations on R2, checking the 44 px minimum postcard target and the restored camera.

Chrome emulates touch, viewport changes and screen insets. Physical devices, on-screen keyboards and mobile browser bars remain untested. No uncaught page errors were recorded.

## Reproduce

Use Python with Playwright, Chrome and Pillow from the repository root. The default ports are 5081 for Wayfinder and 7310 for Gatefold R2. Capture commands accept `--url` to use another local publication and store intermediate observations under `.local-check/gatefold-touch`. The Canvas command uses existing map keys.

```powershell
foreach ($side in 'before','after') {
    python -B game/qa/gatefold_touch.py $side
    python -B game/qa/gatefold_touch.py $side --mode canvas --sectors harbor opal-viaduct montreal cloudbell-conservatory depot
    python -B game/qa/gatefold_touch_safe.py $side
    python -B game/qa/gatefold_touch_actions.py $side
}
python -B game/qa/gatefold_touch_expanded.py after
python -B game/qa/gatefold_touch_report.py seal
```

Run `python -B game/qa/gatefold_touch_report.py verify` to check the saved counts, pose changes, manifests, image dimensions and digests offline.
