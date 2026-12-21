# Cerulean Lift · Two pulls

Open [the offline pulley](index.html) in a browser. Pull twice to reach the upper floor. Lower from either stop, reverse during travel, hand over the parcel or restart. The viewer loads its images from this directory and respects reduced motion.

[41 positions and one handover](film.json) come from the game renderer at 800 × 450 and 2×. The line shortens by 1.54 m per stroke. The small sheave turns as the eye rises. At the top the parcel leaves the hook. Every frame was rendered from the three-dimensional scene and saved losslessly. Only the offline preview rounds to the nearest twentieth of a stroke. In the game the engine builds the mesh for the current level and caches a stationary load per canvas.

The top of the red enamel moves from row 359 to row 188. It disappears at handover. The [motion check](motion.json) samples 324 states and 316 reversals, validates all eleven colours and checks the badge height. The [viewer check](viewer.json) covers two widths with both motion preferences. See the [real input sequences](../story/README.md) for gameplay.

From the repository root, use Node 22+ and Python with Pillow. The third command runs the offline viewer in Chrome with Python Playwright and writes its results.

```powershell
node game/qa/slingpost_motion.mjs
python -B game/qa/slingpost_film.py verify
python -B game/qa/slingpost_reel.py
```

To refresh the pictures with a matching build, replace `verify` in the second command with the local game URL. Use [the gallery](../index.html) for the before and after views.
