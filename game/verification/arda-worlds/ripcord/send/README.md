# Cinder Library · Send the schedule

Open Explore in Cinder Library. Choose **Find book five → Shelf → Four → Ring → Signal → Window → Send**. At 2× the open book, both tips of the gold ribbon and three radio knobs fit in the same view. Try Book and Send to return to it.

Turn or press the compass to choose your own heading. Toggling magnification keeps that choice. If you walk directly from the close-up, the view returns to the route bearing on your first step. At 1× the ordinary view still faces the original direction. The **Binders’ stamp** survey keeps its earlier framing at both zoom levels.

## Paired public views

The screenshots show the complete window. Each count measures visible stitch centres on the actual canvas. Clearance is the shortest distance from the projected gold ribbon to a canvas edge after the update.

| Screen | Hemline | Ripcord | Stitches in frame | Clearance |
|---|---|---|---:|---:|
| 1120 × 790 | [Before](before-1120.jpg) | [After](after-1120.jpg) | 0 → 9 | 17.30 px |
| 320 × 568 | [Before](before-320.jpg) | [After](after-320.jpg) | 0 → 9 | 8.86 px |
| 390 × 844 | [Before](before-390.jpg) | [After](after-390.jpg) | 0 → 9 | 23.93 px |
| 844 × 390 | [Before](before-844.jpg) | [After](after-844.jpg) | 5 → 9 | 3.82 px |
| 915 × 412 | [Before](before-915.jpg) | [After](after-915.jpg) | 5 → 9 | 4.51 px |

The [earlier study](../../hemline/bearing/README.md) changed where a first step would land by about 20 cm. This release keeps the camera on its original course. Only the [Send destination](../../../../work/full-game/PrismYard.Server/wwwroot/frontline-tour.js) requests a close-up angle. [Explore](../../../../work/full-game/PrismYard.Server/wwwroot/client.js) renders that detail standing at −0.012 radians while the movement camera retains 0.18940770554364536 radians. The first manual turn picks up the angle the visitor sees. Moving, jumping, crouching or facing north releases the automatic framing for this visit.

## What was checked

- **1× and repeat visits.** [Desktop before](before-1x-1120.jpg) · [after](after-1x-1120.jpg) · [portrait before](before-1x-320.jpg) · [after](after-1x-320.jpg). Arriving at 1× and zooming out at Send matched. Desktop and portrait canvas hashes were identical across builds. The landscape layout increased canvas height from 73 to 122 and from 92 to 144 native pixels. A separate private run loaded the new stylesheet over the old client to compare equal sizes. Its two 1× canvas hashes also matched. The public photographs use unmodified builds.
- **Movement and input.** At each size, ten successive W steps of 1/60 second covered the first metre. All 50 pairs matched at every step, ending at x −10.650723 and z −15.354884 on level ground. The observer fixes the interval for these steps and for three ArrowLeft updates per run. The recorded physical pose comes from the camera step before the first turn takes over the visible heading. The rendered pose includes that turn. Each run also covers pointer drag, compass, expansion, zoom toggles, return to start and the regular survey.
- **Immediate input.** At desktop and 320, the separate input check toggles zoom and issues a key event together. It also toggles in the capture phase of the first real mouse or emulated touch movement. All eight cases continued from the correct angle and retained manual control through another zoom change.
- **Postcards.** [Desktop before](before-card-1120.png) · [after](after-card-1120.png) · [portrait before](before-card-320.png) · [after](after-card-320.png). All four labelled downloads match their canvas hashes. Saving immediately after magnification produced the same PNG as waiting for the 2× frame, at both sizes.
- **Limits.** These are reduced-motion Chrome runs with a desktop keyboard and mouse, plus emulated touch. The test samples each stitch and the adjacent fold separately. The colour check requires a difference of at least 48 green-channel levels. Legibility still depends on the screen and the viewer. The results cover five screen sizes and the specified actions. They do not measure physical handsets or simultaneous movement and turning.

## Reproduction

The [report](report.json) stores camera traces, sample colours, frame hashes, photos and control results. The [script](../../../../qa/ripcord_send.py) uses Python 3.10+ and Pillow for offline verification. The remaining commands use Playwright, Chrome and the two matching packages. Sealing replaces this archive.

```sh
python -B game/qa/ripcord_send.py verify
python -B game/qa/ripcord_send.py before --url http://127.0.0.1:5081
python -B game/qa/ripcord_send.py after --url http://127.0.0.1:7274
python -B game/qa/ripcord_send.py controls --original http://127.0.0.1:5081 --url http://127.0.0.1:7274
python -B game/qa/ripcord_send.py seal
```

Once Ripcord is on the player port, `python -B game/qa/ripcord_send.py live --url http://127.0.0.1:5081` reruns the five ordinary visits and compares their samples with the preview. The isolated layout and immediate-input checks come from the sealed run.
