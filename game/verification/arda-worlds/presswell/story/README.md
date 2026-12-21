# Ink Junction · Hand press

Open **Explore Ink Junction → Find the bird**. Try **South face → Left sheet** or **North face → Right sheet**, then **See mark → Three → On air → Hand press**. Tap a tin. Mint and red let you retry. Gold unlocks the handle. Pull it to see the sunbird, then save the proof as a postcard.

| 320 × 568 touch emulation | Giltbarb | Presswell |
| --- | --- | --- |
| Choose ink | [Before](before-choose-320.jpg) | [After](after-choose-320.jpg) |
| Red and retry | [Before](before-wrong-320.jpg) | [After](after-wrong-320.jpg) |
| Gold and handle | [Before](before-handle-320.jpg) | [After](after-handle-320.jpg) |
| Mid-stroke | [Before](before-stroke-320.jpg) | [After](after-stroke-320.jpg) |
| Canvas proof | [Before](before-canvasProof-320.jpg) | [After](after-canvasProof-320.jpg) |
| Saved WebGL postcard | [Before](before-webgl-320-motion-proof.png) | [After](after-webgl-320-motion-proof.png) |

## What changed

The [tour](tour.json) records six paired runs and 136 matching stages and camera poses. At 320, 50 press observations have a larger canvas. Its outer rectangle changed from 290 × 198.719 to 336 × 207 CSS pixels at x −8. The inspection window clips its sides. This brings the press closer and keeps the original camera. The saved postcard includes the extra side scenery, measuring 334 × 205 instead of 288 × 197 pixels. The [1120 × 790 view](after-choose-1120.jpg) and [desktop postcard](after-webgl-1120-motion-proof.png) retain their dimensions.

Both widths use WebGL with and without reduced motion plus a reduced-motion run in Canvas. The two moving runs include 24 visits each. The four reduced-motion runs have 22 each. Tests cover physical tin and handle locations, keyboard shortcuts, both zooms, retry, returning to the mark, replay, showing the proof early, reselecting ink and restoring the approach from both entrances. Chrome used muted audio and emulated touch at 320. The keyboard runs also clicked world targets. The separate forward movement check uses ten steps of the game’s solo camera at 60 Hz from the press, with 1 m of travel and 2.15 m initial block clearance. Three downloaded PNGs per publication matched the click-time canvas. All six runs per build completed without page errors.

In `tour.json`, `builds` preserves the source [tour driver](../../../../qa/imprint_tour.py) rows and original scratch filenames. `matches` reports stage, camera and frame comparisons. The gallery uses the 18 pairs in `photos`, each key prefixed with `before-` or `after-`. Only the moving stroke needs a separate motion screenshot. The other moving screenshots are checked at recording time and their hashes remain in the raw rows. Animation phase may vary between captures.

## Replay

Run the offline comparison and check the archived JPEG and PNG hashes from the repository root.

```powershell
python -B game/qa/presswell_story.py verify
```

For a fresh recording with Chrome, Playwright and the matching publications, use separate scratch folders. Only `seal` replaces the archive.

```powershell
python -B game/qa/imprint_tour.py .local-check/presswell-story/repeat/before --url http://127.0.0.1:5081
python -B game/qa/imprint_tour.py .local-check/presswell-story/repeat/after --url http://127.0.0.1:7284
python -B game/qa/presswell_story.py seal .local-check/presswell-story/repeat
```

To check a serving Presswell publication, import [presswell_story](../../../../qa/presswell_story.py) from `game/qa` and call `live(url, touch, folder)` with a new scratch folder. It replays the 24-visit WebGL motion route for the selected input and checks the publication revision, stages, poses, frame dimensions and proof download.
