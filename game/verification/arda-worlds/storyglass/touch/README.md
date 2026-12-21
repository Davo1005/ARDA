# Storyglass touch checks

The [gallery](manifest.json) pairs all 24 sectors at 568 × 320. Each full-screen capture opens the first story through Explore and then opens the journal. The camera uses that stop’s default zoom, 1× for Parallax and Coil Market and 2× for the other 22. The two builds are Gatefold and Storyglass R2.

| Passing views | Gatefold | Storyglass R2 |
|---|---:|---:|
| Closed journal at 568 × 320, default zoom | 5 / 70 | 70 / 70 |
| Open journal at 568 × 320, both zooms | 0 / 140 | 140 / 140 |
| Open journal across all ten size and inset combinations | 300 / 1,400 | 1,400 / 1,400 |
| Postcards pinned at three sizes | 6 / 36 | 36 / 36 |

At 568 × 320, the open journal leaves a 138–145 px high camera frame and every visible toolbar control is at least 44 CSS pixels in both dimensions. No panel lost camera height at this size. The five closed layouts that fit before still fit. Water tug and both Deliver case frames grew from 229 to 242 px. The two Glaze Circuit frames grew from 96 and 97 to 100 px.

## Scope and findings

- The test reads the visible story buttons for each sector. It takes every opening branch, checks the first panel, follows its primary answer to the second panel and returns to Explore. This gives 35 branches and 70 panels. The test does not explore every subsequent answer or ending.
- Each panel opens the journal at its default zoom, rotates through seven ordinary sizes and three simulated inset profiles, then repeats at the other zoom. Chrome reports the applied CSS environment values. The [measurements](measurements.json) list each size and the insets in top, right, bottom, left order.
- The checks inspect control sizes, centre hit tests, text clipping, overlapping rectangles, camera frame, title, movement hint and scroll offsets. Story clues, available choices, camera poses at each zoom, filter counts and map revisions match across builds. The only camera changes were the expected entry and return headings at Salt Archive and Reedline Conservatory. Each branch restored its own original pose.
- The six postcard cases cover both stops of Water tug, Light span, Mend the bowl, Deliver case, Pump air and Save a bloom. Each build saved 12 PNGs, compared the captured camera pixels and caption, pinned the photo, opened it from the saved list, verified the downloaded copy by hash and removed it. The saved list can scroll independently. The pin, recent photo, filter, atlas and confirmation text all fit without scrolling at the top of the journal in R2.
- The first candidate put the long [Cloudbell title](examples/after-cloudbell-conservatory-thread-1-2x-568-safe.jpg) beyond the simulated top inset and the [Deliver case confirmation](examples/after-saffron-tideworks-thread-1-320.jpg) 3 px below the portrait journal. R2 cleared all eight title checks and both confirmations. The minimum measured text clearance across the 36 pinned states is 3 px.

The checks use Chrome touch emulation and WebGL. Native mobile browser bars, physical displays and real cutouts remain untested. No uncaught page errors were recorded.

## Reproduce

Run from the repository root with Chrome, Python, Playwright and Pillow. The capture commands accept `--url`. Their defaults are port 5081 for Gatefold and 7312 for Storyglass R2. Raw observations and PNGs stay under `.local-check/storyglass-touch`.

```powershell
foreach ($side in 'before','after') {
    python -B game/qa/storyglass_touch.py $side
    python -B game/qa/storyglass_touch_actions.py $side
}
python -B game/qa/storyglass_touch_report.py seal
```

Run `python -B game/qa/storyglass_touch_report.py verify` to validate the saved measurements, manifest, dimensions and digests of all 62 images offline.
