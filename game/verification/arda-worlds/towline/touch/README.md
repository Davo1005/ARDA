# Towline · touch exploration

At 320×568 every sector now gives its first story stop a taller view. The median canvas height rose from 136 to 191 pixels at the same 288-pixel width. Gains ranged from 7 to 104 pixels. [The gallery manifest](manifest.json) pairs 24 Waypane and Towline screenshots at the game's own first-stop zoom. [Measurements](measurements.json) record both frame sizes, the revision, motion and the checksums.

## Breakwater · Water tug

| View | Waypane canvas | Towline canvas | Vertical overflow, before → after |
|---|---:|---:|---:|
| 320×568 | [288×69](before-breakwater.jpg) | [288×173](after-breakwater.jpg) | 0 → 0 |
| 568×320 | [502×62](tug/before-webgl-320-landscape-2.jpg) | [289×229](tug/after-webgl-320-landscape-2.jpg) | 157 → 0 |
| 568×320 with Walks | [502×62](tug/before-webgl-320-rotated-walks-2.jpg) | [303×137](tug/after-webgl-320-rotated-walks-2.jpg) | 116 → 0 |
| 640×360 | [574×62](tug/before-webgl-360-landscape-2.jpg) | [301×250](tug/after-webgl-360-landscape-2.jpg) | 116 → 0 |
| 844×390 | [788×122](tug/before-webgl-390-landscape-2.jpg) | [460×280](tug/after-webgl-390-landscape-2.jpg) | 0 → 0 |

At 2×, the upper and lower hourglasses clear the 320×568 frame by 13.66 and 14.14 pixels. The tighter view crops more of the left dial. At [1× in portrait](tug/after-webgl-320-portrait-1.jpg) the whole dial clears the edge by 33.89 pixels and [in landscape](tug/after-webgl-320-landscape-1.jpg) by 31.16 pixels. At the later pump stop the 1× margin is 50.93 pixels. The signs match in WebGL and [Canvas](tug/after-canvas-320-portrait-2.jpg).

The projection check uses the live camera and vertices of the pump, painted dial, hourglasses and fish. Clearance is the distance to the closest edge of the canvas intersected with the viewport. Negative values flag cropping. The checks also reject overlap with Expand. These tests measure framing. They cannot tell whether a player understands the clue.

## Coverage and limits

- Chrome emulated touch with reduced motion. The 24-sector WebGL run used both zooms, the journal, return, a held forward arrow, release, re-entry and a postcard. Both builds stopped in all 24 sectors and restored the entrance camera. In the new build all five motion controls were present, all button and selector centres were reachable outside the scrolling place list and all visible clue lines fit. Opal Viaduct and Frostwheel previously needed 41 pixels of journal scroll to reach the atlas and filter. Both are immediately reachable now.
- Breakwater used WebGL and Canvas at 320×568, 360×640 and 390×844 with rotation, expansion, filters, replay, Hook, Tank glass, both flag actions and [water feedback](tug/after-webgl-320-water-6.jpg). Four arrow taps and all three paces were checked separately. Journal controls still include a 39-pixel filter and 38-pixel pin. At 320×568 the postcard pin required internal scrolling on both builds. The test scrolled it into view and pinned successfully.
- Per build the paired checks cover 288 sector states, 210 Breakwater states and 4 additional pump and water states. All 502 matched camera, choice text, focus and feedback across builds. The 16 old instances of panel overflow and missed motion hints fell to zero. Each run checked 346 visible clue states, 88 projections and 50 downloaded PNGs against the live canvas, filename and caption. All eight equal-size PNG pairs were byte-identical. Twelve journal downloads per build also matched the original PNG bytes.
- Screenshots use a fresh browser context per sector. Actual phones, browser chrome, different fonts and every stop beyond the opening remain outside this sample.

## Reproduce

Run from the repository root with Python, Playwright, Pillow and Chrome. Set PYTHONPATH to the browser tools directory when using the local tools installation. The default comparison uses Waypane on port 5081 and Towline on 7304. Each browser driver accepts an alternate URL via `--url`. Raw files stay in `.local-check/towline-touch`.

```powershell
foreach ($side in 'before','after') {
    foreach ($script in 'towline_touch','towline_touch_tug','towline_touch_controls','towline_touch_pin') {
        python -B -X utf8 "game/qa/$script.py" $side
        if ($LASTEXITCODE -ne 0) { throw $script }
    }
}
python -B -X utf8 game/qa/towline_touch_report.py seal
```

Use `python -B -X utf8 game/qa/towline_touch_report.py verify` for the archived counts, gallery names, photo dimensions and hashes alone. Sealing compares the raw captures and rewrites the gallery.
