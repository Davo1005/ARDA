# Crestmail · A letter from Parallax

The hill crew has stitched its return address into the radio case. The snowy ridge folds into an envelope with a red seal. The sun above the ridge points toward the opening at one o’clock on the star dial. That is when a mirror can carry a message past the AI survey.

| Before | After |
|---|---|
| ![Plain canvas between the straps](views/before-webgl-front-s-1.webp) | ![Mountain letter and matching dial](views/after-webgl-front-s-1.webp) |

## Starting elsewhere

Follow [the checkout instructions](../../../../context/START-HERE.md). From the repository root, use Python 3.10+ and the .NET 10 SDK.

```text
python -B game/qa/crestmail_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -B game/qa/crestmail_smoke.py --url http://127.0.0.1:5081`. The offline check reads the archived results and verifies file hashes with the Python standard library. The URL adds a health check, all 24 live map revisions and both changed assets. These checks describe this release.

Open [Parallax](http://127.0.0.1:5081/?world=observatory) and choose **Explore world → Send a letter**. Press the lit **2×** button once for the [whole radio at 1×](story/after-sunletter-320-wide.jpg). The existing [initial close view](story/after-sunletter-320-letter.jpg) crops the top of the dial. Fit the mirror and aim it between the ivory pins at one o’clock. Try a miss first. Look for the green receipt, then use **Check radio**. Follow the route around the case for the second badge.

Open [the Armenian viewer](index.html) from a local checkout. Select **Երկուսը** and drag the divider. Compare [the stitching](views/after-webgl-crest-s-1.webp) to the earlier cloth. The gallery covers [192 camera pairs](views/comparison.json) and [64 exploration pairs](story/tour.json). It loaded all 512 photos at widths of 320, 390, 760 and 1,280 pixels.

## What changed

* [The fit check](fit.json) measures a 444 × 471 mm patch on each face. The nearest strap is 23.7 mm away. All 124 new faces sit on the existing salvage mesh and use its palette. Placement, collision, dial, steering and game controls stay intact.
* Only the [Listening dish](../../../work/full-game/PrismYard.Server/wwwroot/assets/sector-atlas/02-crew-now.webp) changed in the atlas. [Before encoding](plates.json), 19,145 pixels changed inside the badge rectangle. WebP compression also affects nearby pixels. The other 143 photographs retain their hashes.
* [Both approaches](routes/README.md) keep all 192 hits, 240 stops and 6,656 rival silhouettes. In 54 existing edge cases the server blocks fire through apparent open space. The next cover study has to preserve every successful shot.
* [Across 24 worlds](checks/README.md), both teams retain 384 starts, 150 cover positions and 22 guided walks. All 2,368 fixed visits completed without wall contact. Six existing pursuit contacts remain. All 512 controlled rooms matched when the clock was held constant. Ambience and footsteps start silent and saved choices return.
* [The live replays](live.json) follow 56 states each with a keyboard at 1120 × 790 and emulated touch at 320 × 568, including reduced motion. The twelve mirror positions, eleven misses, receipt and return matched. The initial 2× crop also occurs at desktop width. Testing on a physical phone remains open.
* [Salt Archive](salt/README.md) is a separate offline experiment. Anticipating a crossing and waiting through the second turn kept A6 clear across five update schedules at 1,400 ms. A 1,300 ms departure still comes within 830.86 mm. The game retains its original steering.

## Rendering cost

[Desktop timing](timing.json) covers the badge, dish and reverse approach at two levels of detail. Each mode has 144 paired blocks and 864 completed draws per build. The last column compares the medians within each pair. Measurements are in milliseconds.

| Renderer | Prior median / p95 | Current median / p95 | Median paired change |
|---|---:|---:|---:|
| WebGL 800 × 450 | 3.60 / 5.70 | 3.80 / 6.00 | +0.05 |
| WebGL 360 × 204 | 1.40 / 2.70 | 1.40 / 2.80 | 0.00 |
| Canvas 640 × 360 | 16.60 / 19.30 | 16.50 / 19.10 | 0.00 |

The unchanged WebGL 800 control moved by −0.05 ms. A narrow browser viewport measures the desktop renderer.

## Reproduce the comparisons

[Build inputs](portable.json) and [the local publication](release.json) identify the predecessor, changed assets and server. For the full checks use Node 22+, Chrome, Playwright and Pillow. Keep separate publications under the checkout. The two URLs below stand for those independent servers. Use a disposable checkout for capture commands because they regenerate evidence.

```text
node game/qa/crestmail_fit.mjs .local-check/stitchrail-live .local-check/crestmail-live
python -B game/qa/crestmail_views.py capture --before OLD_URL --after NEW_URL
python -B game/qa/crestmail_cost.py capture --before OLD_URL --after NEW_URL
python -B game/qa/crestmail_tour.py OLD_URL WORK/story-before
python -B game/qa/crestmail_tour.py NEW_URL WORK/story-after
python -B game/qa/crestmail_tour.py seal WORK
python -B game/qa/crestmail_viewer.py
```

Run `python -B game/qa/crestmail_views.py verify` and `python -B game/qa/crestmail_cost.py verify` to check the stored comparisons. The [route](routes/README.md), [room](checks/README.md) and [crossing](salt/README.md) reports include their own replay commands.
