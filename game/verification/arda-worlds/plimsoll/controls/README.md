# Plimsoll · first turns and skiff controls

## Cinder Library

Open *Find book five*, then choose Shelf → Four → Ring → Signal → Window → Send. At 2×, start moving and turning left together. The first step now follows the turn you see on screen. The [earlier build](before-turn.jpg) turned right for one frame before turning left. The [corrected view](after-turn.jpg) follows the page from the first frame. Both photos show the end of ten steps with W and ArrowLeft held.

| First movement after Send | Ripcord | Plimsoll |
|---|---:|---:|
| Visible angle at rest | −0.012 rad | −0.012 rad |
| W + ArrowLeft, first step | +0.151074 rad | −0.050333 rad |
| Change from the visible angle | 9.34° right | 2.20° left |
| Drag left 48 px while moving backward, angle on release | +0.117187 rad | −0.084221 rad |

The close-up has a separate viewing angle. The earlier code discarded it as soon as the player walked, even if a turn began at the same time. [Explore](../../../../work/full-game/PrismYard.Server/wwwroot/client.js) now applies that angle before the movement camera processes a manual turn. The original route bearing still controls a straight first step.

The [recordings](samples.json.gz) cover forward and reverse travel with left, right and no turn at both magnifications. The four combined 2× movements changed as intended. The eight other paths matched frame for frame, including the entire first metre of straight travel in both directions. Each sequence uses ten native camera steps at 60 Hz. The harness fixes the interval and sends key events through the public canvas. It independently recomputes heading and position for each step.

The check also pairs mouse release with reverse, saves the automatic and manual cameras through a journal trip to Kiln Arcade and back, faces north, and restores the entrance. Saving a postcard immediately after switching back to 2× produced the [same PNG](../../ripcord/send/after-card-1120.png). Two simultaneous emulated touches reproduced the first three keyboard steps for forward-left and reverse-right. The camera settled after both releases. The release interval uses the browser clock, so its final position can vary.

## Saffron Tideworks

Choose **Deliver case**. Tap the [middle striped case](after-cargo-normal.jpg), choose Shutter and Sail, then Signal. Tap the [middle switch](after-signal-normal.jpg) and the [lamp on the bow](after-answer-normal.jpg). The [expanded view](after-signal-expanded.jpg) gives the controls more room. Wrong crates and switches return to their respective choices through Retry.

The previous [case](before-cargo-normal.jpg), [switches](before-signal-normal.jpg), [lamp](before-answer-normal.jpg) and [expanded view](before-signal-expanded.jpg) matched their new counterparts. The skiff and its hit logic were unchanged. Each build handled 168 WebGL picks and 28 software Canvas picks, including 40 near an inner edge. All 42 additional taps three pixels outside the radius left the stage unchanged. The regular button alternatives stayed visible, with centres reachable and minimum sides of 44 CSS pixels. Restoring the regular view after expansion makes the buttons available again.

| Landscape screen with insets | Middle width 1× | Middle width 2× | Expanded 1× | Expanded 2× |
|---|---:|---:|---:|---:|
| 740 × 360 | 22.5 | 44 | 44 | 75.7 |
| 844 × 390 | 29.9 | 44 | 44 | 85.6 |
| 915 × 412 | 35.3 | 47.0 | 46.4 | 92.8 |

Widths use CSS pixels through the centre of the target. The [report](report.json) includes heights and the no-inset results. The simulated insets were 44 px on each side and 21 px below. WebGL covered all three sizes and both inset settings. Canvas repeated the smallest inset screen. All runs used Chrome with reduced motion and touch emulation. Physical phones remain untested.

Each crate or switch owns the nearest part of a circular target with at least a 22 px radius. Where the circles overlap, the middle target’s usable width is limited by the spacing of the centres. The table uses that geometry and the actual frame sizes. The script checks representative taps, including two pixels inside the nearest boundary. The single bow lamp has no competing neighbour.

**Remaining limit.** A 1× landscape view can still be hard to tap precisely. The smallest middle target is only 22.5 px across. At the current scale a 44 px width needs about 179 px of canvas height. A follow-up could test a side column for the choices while keeping the expanded control and the labels. In the meantime, 2× or expansion gives at least 44 px in every tested case.

## Repeat

The [test](../../../../qa/plimsoll_controls.py) uses Python 3.10+ and Pillow for verification. Capturing requires Chrome, Playwright and the two matching local builds. The seal step replaces this archive.

```sh
python -B game/qa/plimsoll_controls.py verify
python -B game/qa/plimsoll_controls.py capture .local-check/plimsoll-controls/before --url http://127.0.0.1:5081
python -B game/qa/plimsoll_controls.py capture .local-check/plimsoll-controls/after --url http://127.0.0.1:7274
python -B game/qa/plimsoll_controls.py seal
```

After switching the player to Plimsoll, `python -B game/qa/plimsoll_controls.py live --url http://127.0.0.1:5081` repeats the twelve keyboard paths, pointer, journal and postcard checks and the 28 inset picks on the smallest WebGL screen.
