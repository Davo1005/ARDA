# Glaze Circuit · A bowl for the growers

Open [Glaze Circuit](http://127.0.0.1:5081/?world=seoul) and choose **Mend the bowl**. The sorter rejects a cracked bowl that the growers can still use. Take the jade shard and find the gold lacquer in either order. Choose **Check stamp → Fit leaves**. The two jade inlays sit below the gold seam. The older green leaves belong to the rack behind the bowl. Choose **Sow seeds** to see five shoots rise from the repaired bowl.

| Public tour | Before the change | After the change | After sowing |
| --- | --- | --- | --- |
| WebGL, touch | [Seed tray](before-webgl-320-repair.jpg) | [Seed tray](after-webgl-320-repair.jpg) | [Sprouting bowl](after-webgl-320-grow.jpg) |
| WebGL, keyboard | [Seed tray](before-webgl-1120-repair.jpg) | [Seed tray](after-webgl-1120-repair.jpg) | [Sprouting bowl](after-webgl-1120-grow.jpg) |
| Canvas, touch | [Seed tray](before-canvas-320-repair.jpg) | [Seed tray](after-canvas-320-repair.jpg) | [Sprouting bowl](after-canvas-320-grow.jpg) |
| Canvas, keyboard | [Seed tray](before-canvas-1120-repair.jpg) | [Seed tray](after-canvas-1120-repair.jpg) | [Sprouting bowl](after-canvas-1120-grow.jpg) |

## Visits and returns

The [paired observations](tour.json) cover 108 stops per build. Chrome ran the shard-first and gold-first routes with a keyboard at 1120 × 790 and emulated touch at 320 × 568. Each ran with WebGL and with WebGL unavailable to exercise Canvas. All four tests used reduced motion. Every clue, story button, camera and badge matched between builds. All choices passed centre hit tests. No page errors were recorded.

- Each route pair includes **Before → After**, **Start again** from both the planted and rejected views, and three exact returns to the saved pose and zoom. One return goes directly from the joined bowl to the opening view.
- Each run also closes exploration from the joined bowl, reopens it and visits the ordinary tour. The rack has 621 faces on reopening, on all three returns and on the ordinary tour. In Seedrise only the joined stage uses 581 faces.
- Each input traversed at least a metre at both the unplanted stop at 1× and the planted stop at 2×. All eight walks per build stopped after release. A fixed ten-step camera probe measured 1 m of level travel at both stops, with 0.85 m and 1.649 m of starting clearance.

## Postcards

The [driver](../../../../qa/seedrise_story.py) saves 32 postcards per build. Eight use the same click as **Fit leaves** or **Sow seeds**. The save handler runs after the game's button handler and before another animation frame can draw. Focus has already returned to the scene. Each downloaded image matches the canvas captured at the save click. The place caption, footer and camera were also checked.

All 16 planted images matched pixel for pixel. All 16 unplanted images changed. The table counts changes of at least 32 levels in any colour channel in the **Seed tray** postcards, excluding the unchanged footer.

| View | 1× | 2×, immediate | Expanded 1× | Expanded 2× |
| --- | ---: | ---: | ---: | ---: |
| WebGL 320 | [518](after-webgl-320-repair-1.png) | [1,962](after-webgl-320-repair-2.png) | [896](after-webgl-320-repair-1-large.png) | [3,728](after-webgl-320-repair-2-large.png) |
| Canvas 320 | [494](after-canvas-320-repair-1.png) | [1,926](after-canvas-320-repair-2.png) | [882](after-canvas-320-repair-1-large.png) | [3,626](after-canvas-320-repair-2-large.png) |
| WebGL 1120 | [10,296](after-webgl-1120-repair-1.png) | [39,242](after-webgl-1120-repair-2.png) | [12,111](after-webgl-1120-repair-1-large.png) | [48,179](after-webgl-1120-repair-2-large.png) |
| Canvas 1120 | [10,002](after-canvas-1120-repair-1.png) | [37,753](after-canvas-1120-repair-2.png) | [11,737](after-canvas-1120-repair-1-large.png) | [46,712](after-canvas-1120-repair-2-large.png) |

## Desktop footer trial

On a 1120 × 790 desktop, the single-choice **Seed tray** view needs 61 px of scrolling to see the movement hint. The story buttons and clue remain accessible. The other single-choice stops need 76 px. Both builds show this behaviour. The 320 × 568 touch view fits.

The [separate browser trial](fit.json) lets the picture shrink when the repair badge is active and the second choice is hidden. The [installed view](installed-fit.jpg) has a 1044 × 628 canvas. The [test view](trial-fit.jpg) measures 1044 × 567 and shows the keyboard hint. Both retain the bowl, gold seam and jade inlays. The trial leaves the installed game unchanged.

Five desktop sizes from 900 × 700 to 1440 × 900, two zoom levels and eight stops gave 80 paired layouts. The six single-choice stops previously scrolled by 46–121 px in all 60 cases. The trial eliminated this overflow while preserving frame width, camera poses and button access. The two controls, the start and the planted bowl, kept their frame sizes. Check open journals, expanded and compact views, Canvas, exits and saved images before extending this to the game.

## Repeat

Use Python 3.10 or later, Pillow, Playwright and Chrome. Run the following from the repository root. The two verification commands use the archive.

```powershell
python -B game/qa/seedrise_story.py verify
python -B game/qa/seedrise_story_fit.py verify
```

To collect new pairs, serve Pinroll on 5081 and Seedrise on 7288. Only the `seal` commands replace the evidence in this folder. The [layout trial](../../../../qa/seedrise_story_fit.py) uses a temporary stylesheet inside the test tab.

```powershell
python -B game/qa/seedrise_story.py before --url http://127.0.0.1:5081
python -B game/qa/seedrise_story.py after --url http://127.0.0.1:7288
python -B game/qa/seedrise_story.py seal
python -B game/qa/seedrise_story_fit.py capture --url http://127.0.0.1:7288
python -B game/qa/seedrise_story_fit.py seal
```

For a fresh WebGL run on a serving Seedrise build, run `python -B game/qa/seedrise_story.py live --url http://127.0.0.1:5081`. Touch remains unverified on physical devices.
