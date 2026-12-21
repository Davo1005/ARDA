# Breakwater · Water tug touch trial

With one finger walking, a tap with a second finger did nothing on the lens button. The [private trial](../../../../qa/potsherd_touch_build.py) follows the second contact from press to release. It checks that the visitor is still at the same stop and cancels if the finger moves more than 12 CSS pixels. The existing camera still handles the move. The public game retains its existing inputs.

Compare [320 before](prior-320-release.jpg) and [after](test-320-release.jpg), then [390 before](prior-390-release.jpg) and [after](test-390-release.jpg). The [walking view](test-1120-walk.png) and [tank approach](lens-320-tank-ready.jpg) show the camera targets.

| Chrome touch emulation | Previous camera | Trial |
| --- | ---: | ---: |
| Lens changes during the two second-finger taps at 320 | 0 | 2 |
| Same at 390 | 0 | 2 |
| Lens changes during held touch travel | 0 | 2 |
| Lens changes during keyboard and hybrid travel, each | 2 | 2 |
| Extra changes after cancellation or dragging away | 0 | 0 |

The [trace](walk.json) covers 88 frames per portrait size on the prior camera and 90 on the trial. The separate held-input runs collected 301 and 303 frames. Pinch in and out, reversing zoom after 32 ms, a 96 ms update and walking through the transition passed. Eight screen sizes covered 272 choices, 144 poses and 32 ordinary controls. The archive includes 12 postcards among 28 images.

These are browser simulations. Before considering a public change, check interruptions by a third contact, focus loss and a stop change between press and release. Repeat on touch hardware. A browser cancellation in this test ends the entire active gesture.

## Repeat

Use `python -B game/qa/potsherd_walk.py verify` for the [archived run](frames.json.gz). For a new test, create the private copies from the repository root. These wrappers apply the earlier camera experiment to the checked-out client. The recorded pair predates the Reeds button move.

```sh
python -B game/qa/waxmark_walk_build.py .local-check/tug-prior
python -B game/qa/potsherd_touch_build.py .local-check/tug-test
```

Run each server in its own terminal with its own data directory. Use a third terminal with Chrome and Python Playwright for the captures.

```sh
python .local-check/tug-prior/tools/run_local.py --port 7284 --data-dir .local-check/tug-prior/data
python .local-check/tug-test/tools/run_local.py --port 7285 --data-dir .local-check/tug-test/data
```

```sh
python -B game/qa/potsherd_gestures.py .local-check/tug-photos
python -B game/qa/potsherd_walk.py sweep --folder .local-check/tug-photos
```

Only `python -B game/qa/potsherd_walk.py seal --folder .local-check/tug-photos` replaces this archive.
