# Breakwater · interrupted taps

The [preceding camera](../../potsherd/walk/README.md) allows a second finger to tap the zoom button while the first keeps walking. A third contact on the scenery went unnoticed by the lens control. Releasing the lens still changed zoom. This [private change](../../../../qa/rivetmark_touch_build.py) cancels the pending tap on any third touch, before the target handles the event. The public game uses neither camera experiment.

| Touch emulation | Earlier camera | With cancellation |
| --- | --- | --- |
| 320 × 568 | [Unwanted zoom change](prior-320-thirdGone.jpg) | [Lens stays close](test-320-thirdGone.jpg) |
| 390 × 844 | [Unwanted zoom change](prior-390-thirdGone.jpg) | [Lens stays close](test-390-thirdGone.jpg) |

## What the recordings show

[Both runs](walk.json) start a walk with one finger, then touch the lens with a second. In one case the third finger releases first. In the other the lens finger lifts first. Both orders led to a stray click on both emulated phones. The trial removed all four stray clicks. The movement finger may lift before a valid lens tap. A fresh tap works after cancellation.

The [interruption driver](../../../../qa/rivetmark_interrupt.py) uses Chrome's touch protocol, a fixed animation clock and a simulated window blur. It also cancels a gesture and returns to the starting stop by keyboard before the fingers lift. None of those actions produced a lens click. The four traces hold 32 sequences with 70 frames per prior run and 68 per trial. Each missing frame was a redraw triggered by an unwanted click.

Ordinary second-finger taps, drag-away, cancellation, pinch, rapid reversal and delayed frames retained identical camera and touch traces in both runs. The keyboard, touch and mixed held-input traces matched and reached the dock at z = −5.925. The [archive](frames.json.gz) includes 272 choices, 144 poses, 32 ordinary controls and 32 photos across the studies. Live postcard turns use real elapsed time. Each must match its own raw bearing and restore the start.

The blur event is simulated. We still need real app switching, actual touch hardware, orientation changes and tests with a third contact arriving on another movement key. Keep the change in test copies pending those results.

## Repeat

Run `python -B game/qa/rivetmark_walk.py verify` from the checkout root. To recapture, create two new private folders. Launch the last two commands below in separate terminals. Each uses its own local data.

```sh
python -B game/qa/potsherd_touch_build.py .local-check/rivetmark-tug-prior
python -B game/qa/rivetmark_touch_build.py .local-check/rivetmark-tug-test
python .local-check/rivetmark-tug-prior/tools/run_local.py --port 7284 --data-dir .local-check/rivetmark-tug-prior/data
python .local-check/rivetmark-tug-test/tools/run_local.py --port 7285 --data-dir .local-check/rivetmark-tug-test/data
```

With Python Playwright and Chrome, collect the baseline, the interruptions and the trial sweep. The final command replaces the evidence in this folder.

```sh
python -B game/qa/potsherd_gestures.py .local-check/rivetmark-tug-photos
python -B game/qa/rivetmark_interrupt.py .local-check/rivetmark-tug-photos
python -B game/qa/rivetmark_walk.py sweep --folder .local-check/rivetmark-tug-photos
python -B game/qa/rivetmark_walk.py seal --folder .local-check/rivetmark-tug-photos
```
