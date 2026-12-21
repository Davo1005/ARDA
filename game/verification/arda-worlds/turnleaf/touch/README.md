# Turnleaf touch checks

[24 sector pairs](manifest.json) show the first recorded third screen in each sector with All places open at 568×320. [Measurements](measurements.json) include the three decisions, current stop, map revision, scores and photo digests. The [extra examples](examples/) compare tighter controls at 480 and 511 px and the Rain Gardens tray at 568 px.

## Coverage

A touch-enabled Chrome session followed the story controls in the [Storyglass branch inventory](../../storyglass/checks/depth.json). Before uses Storyglass R3 on 5081 and after uses Turnleaf R1 on 7321. Each run chose north and 2× on entry, followed all 124 three-step paths across 24 sectors, changed zoom in the story and returned to the saved pose. The comparison checks unchanged camera, map revision, choice labels, clue, place list and keyboard focus across the two packages.

The open journal uses seven flat profiles at 568×320, 320×568, 844×390, 640×360, 699×320, 700×320 and 512×320. Simulated cutouts add 568×320 with 8/16/12/16 px, 390×844 with 47/0/34/0 px and 844×390 with 0/47/21/47 px in top/right/bottom/left order. Each profile includes 1× and 2×. Flat 480×320 and 511×320 run separately in fresh sessions to keep the wider devices' cutouts out of the comparison.

| Panel | Storyglass | Turnleaf |
| --- | ---: | ---: |
| Ten journal profiles, both zooms | 2,480 / 2,480 | 2,480 / 2,480 |
| 568×320 closed at the story's initial zoom | 123 / 124 | 124 / 124 |
| 480×320 closed, both zooms | 168 / 248 | 248 / 248 |
| 511×320 closed, both zooms | 206 / 248 | 248 / 248 |
| 480×320 open, both zooms | 236 / 248 | 248 / 248 |
| 511×320 open, both zooms | 248 / 248 | 248 / 248 |
| Total | 3,461 / 3,596 | 3,596 / 3,596 |

Turnleaf passed the button size, hit, overlap, overflow, frame, title, hint and safe area checks. The smallest target measured 44 px on either axis. Rain Gardens' Hidden tray journal label now fits a 42 px inner height, down from 43 px of text. The outer target remains 44 px. The crew log's latest three choices matched the decisions in reverse order, with the newest stop as the heading. All lines fit the scrollable journal. At 568×320, 248 reviews scrolled to each row, checked its center and restored the journal scroll position. A player may need to scroll inside the journal to read the whole log.

The ten main profiles preserved the game frame and title font. Compact controls at 480 and 511 px kept the title font and changed the frame height. At 480 px with the journal open, eight Frostwheel views lost 12 px and the other 240 views gained 2–4 px. At 511 px all open views grew. The closed compact frame minimum rose from 62 to 78 px, with individual views changing by −13 to +43 px.

## Additional checks on Turnleaf R2

On port 7322, all eight [Saffron Tideworks](examples/r2-saffron.jpg) third screens passed closed at both zooms across 512×320, 512×332, 559×320 and 560×320. Of 64 views, 32 had the skiff state.

A separate [Cloudbell Conservatory stress test](examples/r2-stress.jpg) exposed a limit. Follow the primary story action three times to East gate, open All places and apply the 844 px device's 0/47/21/47 px cutouts at 480×320. This artificial combination leaves 386×299 px usable. The Atlas control sits partly below the journal's fold, overlaps the pace selector by 70×23 px and misses its center tap. The flat 480 px results above use zero cutouts.

## Final check on Turnleaf R3

On port 7323, the [same stress case](examples/r3-stress.jpg) fits the filter and Atlas control together. The Atlas center is reachable, the overlap is gone and the game frame remains 69 px high. This supplementary result supersedes the R2 limit for the tested combination of cutouts.

The full flat 480×320 and 511×320 repeat passed 992/992 views, covering each of the 124 routes with the journal open and closed at both zooms. Frame and button sizes matched R1 throughout. Saffron Tideworks passed all 64 checks again. These samples cover the third screens. The opening Water tug has separate controls.

## Replay

Run from the repository root with Python, Playwright, Pillow and Chrome available. Start the four local builds on the ports listed above, or override each browser run with `--url`. A clean capture measures title fonts directly. The first Storyglass archive lacked the open font field, so a second pass measured the first route in each sector at the same profiles to supply the shared title size. `seal` checks the raw sessions and regenerates this folder's evidence. `verify` checks the saved totals, profile matrix, image dimensions and digests offline.

```powershell
python -B game/qa/turnleaf_touch.py before
python -B game/qa/turnleaf_touch.py after
python -B game/qa/turnleaf_touch.py before --boundaries
python -B game/qa/turnleaf_touch.py after --boundaries
python -B game/qa/turnleaf_touch_limits.py
python -B game/qa/turnleaf_touch.py after --boundaries --url http://127.0.0.1:7323 --folder .local-check/turnleaf-touch/r3
python -B game/qa/turnleaf_touch_limits.py --url http://127.0.0.1:7323 --folder .local-check/turnleaf-touch/r3
python -B game/qa/turnleaf_touch_report.py seal
python -B game/qa/turnleaf_touch_report.py verify
```
