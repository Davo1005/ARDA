# Rime Ferry · Load the nursery trays

The AI has sealed the canal. In [Rime Ferry](http://127.0.0.1:5081/?world=stockholm), choose **Load ferry → Read seals → Find call → Trace call → Find lever → Check ferry → Use crane**. The crew put a dark tag outside each loading frame. One white mark matches the sunflower tray on the left. Two match the spruce tray on the right. Either can travel first.

| At the crane | Seedrise | Quaymark |
| --- | --- | --- |
| First clue | [320](before-cue-320.jpg) · [1120](before-cue-1120.jpg) | [320](after-cue-320.jpg) · [1120](after-cue-1120.jpg) |
| Sunflowers | [320](before-webgl-320-sunPick.jpg) · [1120](before-webgl-1120-sunPick.jpg) | [320](after-webgl-320-sunPick.jpg) · [1120](after-webgl-1120-sunPick.jpg) |
| Spruces | [320](before-webgl-320-firPick.jpg) · [1120](before-webgl-1120-firPick.jpg) | [320](after-webgl-320-firPick.jpg) · [1120](after-webgl-1120-firPick.jpg) |
| Wrong frame | [WebGL](before-webgl-320-sunMiss.jpg) · [Canvas](before-canvas-320-sunMiss.jpg) | [WebGL](after-webgl-320-sunMiss.jpg) · [Canvas](after-canvas-320-sunMiss.jpg) |
| Occupied frame | [WebGL](before-webgl-320-firFull.jpg) · [Canvas](before-canvas-320-firFull.jpg) | [WebGL](after-webgl-320-firFull.jpg) · [Canvas](after-canvas-320-firFull.jpg) |
| Signal crew | [320](before-webgl-320-done.jpg) · [1120](before-canvas-1120-done.jpg) | [320](after-webgl-320-done.jpg) · [1120](after-canvas-1120-done.jpg) |

## Routes and retries

The [recordings](tour.json) cover 256 paired stops. Each build ran in Chrome with a keyboard at 1120 × 790 and emulated touch at 320 × 568. Both inputs used WebGL and then Canvas with WebGL unavailable. Physical touch devices remain untested.

- Each run completed both orders at 2× with motion enabled, then both orders at 1× with reduced motion. Selecting the wrong frame kept the tray suspended. Trying an occupied frame protected the seated tray. Each of the eight retries per run showed a red cross on the attempted side and accepted the correction.
- **Unload** cleared both trays. **Signal crew**, **Replay lights**, **See nursery**, **Check ferry** and **New cargo** led to the expected stages. All three returns per run restored the saved pose and zoom. Closing with spruces suspended and reopening restored the original view. The ordinary tour still reached the lock and hand release.
- Holding the forward control at the crane moved the visitor at least a metre with sunflowers suspended. The camera stopped after release. A separate ten-step probe measured a metre of level travel and 2.25 m of initial clearance.
- The first crane clue now says **Read the white marks beside the frames. Which tray goes aboard first?** All other clues, choices, layouts and cameras matched. All recorded story buttons passed centre hit tests. Touch buttons measured at least 44 px in each dimension. At the **Winter ferry** entrance the desktop movement hint still requires 95 px of scrolling. The crane choices fit without scrolling.

## Motion and postcards

The [driver](../../../../qa/quaymark_story.py) records the geometry the ferry scene sends to the renderer. It checks the position of each tray against the original 0.93 m descent over 880 ms and the damped sideways swing. Tolerances allow 0.2 mm horizontally and 0.9 mm vertically for rounded timestamps and coordinates. In every animated delivery the tray passed through an intermediate height and reached the shelf. The three lights turned green in order at 230 ms intervals. With reduced motion the trays settled immediately and all three reply lights appeared together.

The save handler runs immediately after the story action in the same click. All 24 saved postcards per build matched the canvas at that instant, retained the **Bow crane** caption and recorded the new frame with focus on the view. The [immediate signal](after-webgl-320-done-2.png) shows the first green lamp. The [settled signal](after-webgl-320-done.jpg) shows all three.

| First held frame | 1× reduced motion | 2× moving |
| --- | --- | --- |
| Sunflowers, WebGL | [Before](before-webgl-320-sunPick-1.png) · [After](after-webgl-320-sunPick-1.png) | [Before](before-webgl-320-sunPick-2.png) · [After](after-webgl-320-sunPick-2.png) |
| Spruces, Canvas | [Before](before-canvas-320-firPick-1.png) · [After](after-canvas-320-firPick-1.png) | [Before](before-canvas-320-firPick-2.png) · [After](after-canvas-320-firPick-2.png) |

The pixel counts in `differences` cover entire frames, including moving cargo. The `strong` field counts a difference of at least 32 levels in any RGB channel. The first animation timestamp can differ slightly between runs. The `photos` keys map 48 pairs to the SHA-256 digests of the files beginning with `before-` and `after-`. The separate `cues` list covers the two first-clue pairs. The original first-clue screenshots came from the [Seedwake driver](../../../../qa/seedwake_tour_check.py) on the same Seedrise build. Repeating this test now saves those views directly.

## Repeat

Python 3.10 or later and Pillow suffice to verify the archive. Use `python -B game/qa/quaymark_story.py verify`. With Playwright and Chrome installed, repeat the WebGL routes on the running game using `python -B game/qa/quaymark_story.py live --url http://127.0.0.1:5081`.

To compare two published builds, serve Seedrise and Quaymark locally. The first two commands save new observations in scratch space. The last replaces the archived evidence.

```powershell
python -B game/qa/quaymark_story.py before --url http://127.0.0.1:5081
python -B game/qa/quaymark_story.py after --url http://127.0.0.1:7291
python -B game/qa/quaymark_story.py seal
```
