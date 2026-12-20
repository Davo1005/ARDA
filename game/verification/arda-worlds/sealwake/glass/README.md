# Three drops on the float

[Before at 2×](before-1120-2.png) · [After at 2×](after-1120-2.png) · [Comparison data](comparison.json) · [Controls](../../../../qa/sealwake_glass.py) · [Pixel test](../../../../qa/sealwake_glass.js)

## When the light changes

The previous run showed [two carriers coming in](../../tuglight/ferry/README.md). Its actual tow completion and checked image were identical. [The early browser trial](../../tuglight/seal/README.md) put a highlight on the static flask. The new release matches both of that trial's checked PNGs at 2×. All captures here use the real game scripts.

At 2× we let the tow progress through an intermediate value and finish before inspecting the seals. At 1× we replayed with reduced motion. The boats reached the gate in one step. Across all six pairs the docked frame stayed the same on the two builds. The twelve downloaded postcards each reproduced their own visible canvas above the caption.

| Browser viewport | Actual canvas | WebGL changed pixels 1× / 2× | Canvas changed pixels 1× / 2× |
|---|---|---:|---:|
| 320 × 568 | 288 × 141 | 8 / 29 | 8 / 26 |
| 1120 × 790 | 1044 × 552 | 94 / 358 | 132 / 428 |
| 1920 × 1200 | 1328 × 898 | 201 / 765 | 284 / 914 |

For the control we repeated the **same checked camera** with the signal off, on, then off. This accounts for the different height of the lens at each zoom and any layout changes between actions. Every changed pixel centre lies inside the projected twelve-sided surround. The control returned to the same image in both renderers.

The comparison also hashes all ferry faces at progress 0 through 1 in steps of 1/60. The new checked faces are absent at every earlier sample, including a deliberately set check flag. All 112 existing faces match on arrival. The [angle tests](../routes/README.md) also cover the opposite side of the gate, both banks and active play.

Use Python with Playwright, Chrome and Pillow for the full browser checks. From the repository root the following commands verify the saved results.

```powershell
python -B game/qa/sealwake_glass.py verify
python -B game/qa/sealwake_tour.py
python -B game/qa/sealwake_cost.py verify
```
