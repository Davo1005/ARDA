# Breakwater · a lower lens while standing

The original [private camera](../../copperband/walk/README.md) applied a second height offset to crouching players. It also moved the eye by 100 mm on a paused zoom switch. We built two private copies from the same files. Both use the alternate Water tug framing. The [second copy](../../../../qa/waxmark_walk_build.py) leaves a crouched player at the normal 0.95 m eye. After movement, zoom blends the standing offset with a smoothstep over ten 16 ms updates. Turning away and back to the exact starting bearing now keeps manual aim through both zoom switches.

| Old trial | New trial |
|---|---|
| [Crouch, keyboard](old-1120-low.jpg) | [Crouch, keyboard](new-1120-low.jpg) |
| [Crouch, touch](old-320-low.jpg) | [Crouch, touch](new-320-low.jpg) |
| [Zoom switch at 0.768 m](old-1120-wide.jpg) | [First two ticks of the transition](new-1120-wide.jpg) |
| [Jump](old-1120-jump.jpg) | [Jump](new-1120-jump.jpg) |
| [Postcard after turning](old-320-turn.png) | [Postcard after turning](new-320-turn.png) |

## Results

[Keyboard and emulated touch](walk.json) repeated the walk, return, crouch, turn and paused zoom sequence. Keyboard also jumped. In all 614 frames the physical pose matched. On both inputs the crouch at the origin rose from 610 to 950 mm. The standing view starts at 990 mm. The paused zoom at 0.768 m no longer shifts the eye in the redraw itself. The largest eye change across a sampled zoom and walking update was 60.79 mm, including travel.

[The held-input test](../../../../qa/waxmark_hold.py) added 602 frames. The player turned away and returned to the initial 0.026 rad bearing. Zoom previously rotated the view by 9.37°. It now preserves that bearing. After facing north, each input reached the same dock collision limit at z = −5.925 m and walked back through the viewpoint. Both keyboard movement and held touch with the Z key changed zoom mid-stride. The first redraw shifted by +220.32 mm going out and −119.27 mm coming back in the old trial. In the new trial both redraws kept their previous height.

In the touch-only test, pressing the zoom button with a second finger while holding a direction produced **no zoom change** in either copy. The touch test held both contacts and released them together. Test independent release, cancellation, pinch and a physical phone before adoption. The maximum weight update caps elapsed time at 32 ms. Check slow frames and repeated reversals as well.

[Eight viewport sizes](frames.json.gz) matched the earlier tug projections, 144 camera poses, 272 choices and 32 ordinary controls. We verified 12 downloaded postcards against the corresponding canvas pixels before archiving. The [320 px expanded view](lens-320-tank-expanded.jpg) still gives the flag more room. Both variants remain separate from the player release.

## Repeat

From the repository root with Python, Chrome, Playwright, Pillow and .NET 10, build two fresh local copies and start each server in a separate terminal.

```text
python -B game/qa/dewlace_turn_build.py .local-check/tug-old --fixed
python -B game/qa/waxmark_walk_build.py .local-check/tug-new
python .local-check/tug-old/tools/run_local.py --port 7284 --data-dir .local-check/tug-old/data
python .local-check/tug-new/tools/run_local.py --port 7285 --data-dir .local-check/tug-new/data
```

Use [the driver](../../../../qa/waxmark_walk.py) to capture in scratch. Only the second command replaces the saved evidence. The third checks the archive offline.

```text
python -B game/qa/waxmark_walk.py capture --scratch .local-check/tug-runs
python -B game/qa/waxmark_walk.py seal --scratch .local-check/tug-runs
python -B game/qa/waxmark_walk.py verify
```
