# Coil Market · kitchen corner

At heading 107 in the [original room replay](../pinwing/motion/README.md), a shot grazes the target cylinder. The visible body is still behind the corner at the initial position. The target is crouched. The observer either stands (SC) or crouches (CC).

In [the measurements](matrix.json), all 324 initial readings returned zero body pixels. They cover both observers, three outfits, rest and eight stride phases, three frame sizes and two renderers. The walking poses keep the target in place. After 16 ticks of negative lateral input by the observer, all 36 stationary controls showed the body. At 480 × 270 the Wayfinder controls reproduced the earlier 517 / 764 and 310 / 851 pixels on WebGL / Canvas respectively.

Keys are the original room key followed by outfit and phase. Phase −1 means rest. Phases 0 through 7 step by π/4. Each pair counts visible body pixels in WebGL then Canvas. The camera and stance come from the recorded room. This is a visual replay. No new damage outcome is inferred from the mask.

With Python, Chrome, Playwright, Pillow and NumPy installed, run from the repository root against the current game.

```powershell
python -B game/qa/kitchen_tangent.py http://127.0.0.1:5081 .local-check/kitchen-tangent/matrix.json
```

Next, isolate the near wall tile at eye height. Keep the counter, 310 mm passage, 450 mm hit radius and all 508 open controls.
