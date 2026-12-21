# Wayfinder touch checks

Bridgeview and Wayfinder ran from separate local publications in Chrome with touch emulation. The 24 paired [near views](near/manifest.json) and 24 paired [far views](far/manifest.json) show the entire 568 × 320 screen at 1× with the journal closed. [The combined index](manifest.json) uses paths relative to this directory.

| Check | Bridgeview | Wayfinder |
|---|---:|---:|
| WebGL rotation views passing | 960 / 1,920 | 1,920 / 1,920 |
| Canvas fallback views passing | 200 / 400 | 400 / 400 |
| Restored views, magnification, returns and crossing | 319 / 435 | 435 / 435 |
| WebGL views with outer panel overflow | 765 | 0 |
| WebGL views missing a control centre | 676 | 0 |
| Smallest WebGL control dimension | 38 px | 44 px |
| 568 × 320 frame height, journal closed | 62 px | 243 px |
| 568 × 320 frame height, journal open | 62 px | 142–147 px |

## Coverage

Each sector takes the near stop, its detour, the crossing, the far stop and the opposite detour, then returns to entry. Twelve reach Crew mark first and twelve reach Machine log first. For each of the four outpost views we rotate through 320 × 568, 360 × 640, 390 × 844 and 420 × 900 and their landscape counterparts, plus 699 × 320 and 700 × 320. We repeat with the journal open. Five sectors repeat under Canvas fallback.

A passing view fits the outer panel without scroll, keeps the frame and its centre visible, shows the clue and controls hint, and provides reachable controls at least 44 CSS pixels across both axes. The button checks include text clipping, centre hit tests and viewport bounds. The place list can scroll inside the journal. The entry and exit have no outpost clue and are checked separately. Camera position, facing, magnification, route text, buttons, map revision and return focus were compared across builds.

Each build produced 232 route PNGs, one at 1× in portrait and one at 2× in landscape per stop and renderer run. Each picture matched its own rendered frame and expected caption and pose. The changed aspect ratio affects framing. Only the JPEG screen evidence and [summary](measurements.json) are retained here.

## Journal actions and limits

- Breakwater, Opal Viaduct and Switchyard each ran with both renderers. Across six visits the 90 coordinate taps needed 16 scroll adjustments on Bridgeview and none on Wayfinder. Holding forward and releasing moved and stopped at all 12 stops. Every stop now offers the movement button directly. The six filters kept matching result counts. Each latest picture was pinned, opened from its saved row, exported with identical PNG hash, then removed.
- Breakwater near now goes from 91 px of journal scroll after export, to 53 after removal, to zero when switching to All places. All 12 switches reached zero. A separate check at both ends in six sectors set a deliberate 47 px scroll. Closing and reopening the same filter preserved 47 px in every case.
- Six sectors repeated both stops with a pinned card at 18 sizes. The filter, atlas, recent image and pin fit all 216 views. Older pinned rows intentionally scroll. Two extra boundary cases show a small [feedback overhang](examples/pinned-frostwheel-far-512.jpg) at Frostwheel, 512 × 320, on both ends. The status box extends 0.59 px past the journal edge and the browser text range by 1 px. All nine sample points are visible and the screenshot shows readable text. These cases are recorded separately from the main matrix.
- The checks use emulated touch and viewport changes. They do not cover device browser chrome, physical safe areas or translated text. No uncaught page errors were recorded.

## Reproduce

Use Chrome, Python, Playwright and Pillow from the repository root. The defaults expect Bridgeview on port 5081 and Wayfinder on 7308. Each capture command accepts `--url`. The five world keys below select existing maps. Raw captures stay in `.local-check/wayfinder-posts`.

```powershell
foreach ($side in 'before','after') {
    python -B game/qa/wayfinder_posts.py $side
    python -B game/qa/wayfinder_posts.py $side --mode canvas --sectors harbor opal-viaduct montreal cloudbell-conservatory depot
    python -B game/qa/wayfinder_posts_actions.py $side
}
python -B game/qa/wayfinder_posts_edges.py after
python -B game/qa/wayfinder_posts_report.py seal
```

Run `python -B game/qa/wayfinder_posts_report.py verify` to check the saved measurements, gallery paths, image dimensions and digests offline.
