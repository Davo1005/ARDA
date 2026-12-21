# Cinder Library · a private angle for Send

**Recommendation** — test a 2× framing change for Send in the next build. Keep the current 1× bearing and the Binders’ stamp survey. The trial shows the forked ribbon, three knobs and the schedule together at 2×. Its direct change to the destination also turns the ordinary view, so it needs another pass before release.

| Screen | Original 2× | Trial 2× | Stitch centres in frame | Trial clearance |
|---|---|---|---:|---:|
| 1120 × 790 | [Radio](original-1120.jpg) | [Schedule](trial-1120.jpg) | 0 → 9 | 17.30 px |
| 320 × 568 | [Radio](original-320.jpg) | [Schedule](trial-320.jpg) | 0 → 9 | 8.86 px |
| 390 × 844 | [Samples](report.json) | [Samples](report.json) | 0 → 9 | 23.93 px |
| 844 × 390 | [Partial page](original-844.jpg) | [Whole ribbon](trial-844.jpg) | 5 → 9 | 2.29 px |
| 915 × 412 | [Samples](report.json) | [Samples](report.json) | 5 → 9 | 2.88 px |

The [browser study](../../../../qa/hemline_bearing.py) used Hemline on both sides. One page per input type received a private replacement for the Send destination in `frontline-tour.js`. The other pages loaded the original script. All screenshots show the browser viewport. The regular game and [public captures](../story/README.md) keep their original camera.

```js
const safe=stop({...crew,yaw:-.012,lowPanel:false},"The binders have the next frequency. The AI still sees just four books.");
```

The original camera points at 0.18940770554364536 radians. Magnifying lowers its eye to 0.95 m. Turning alone leaves part of the ribbon above the frame on the ordinary desktop and portrait views. The trial keeps eye height at 1.33 m and turns to −0.012 radians. Feet stay at (−10.839, 0, −16.337). The first metre forward was clear in both separate ten-step movement probes, with 2.262 m of initial horizontal clearance. For straight travel, a one-metre step along each bearing would end about 20 cm apart. This estimate uses the yaw difference. The probes check distance and clearance.

## Findings and limits

- Each paired run used Find book five → Shelf → Four → Ring → Signal → Window → Send. The check covered arrival, expansion, 1×, 2× again and Book → Send. Selecting north kept yaw at zero across another zoom cycle. Return to start restored the starting camera. The survey still arrived at the original angle and lowered the eye when magnified.
- The [report](report.json) records the native canvas and CSS dimensions separately. Clearance measures the shortest distance from the ribbon’s projected bounds to a canvas edge. The two fork tips and three knob centres remained visible in every trial. At 2× all nine stitches were on screen and distinct from the adjacent fold. The narrowest margin was only 2.29 native pixels.
- At 1× all nine centres stayed in frame in both versions. On the 73-pixel-high landscape canvas, seven original centres and six trial centres cleared a 48-level green-channel difference from the dark fold. That threshold describes sampled colour separation. Human readability at that scale remains uncertain.
- These are reduced-motion Chrome checks with keyboard and emulated touch. The touch page changes size between visits. Results do not cover physical phones, all renderers, or sustained movement. For a follow-up, enter the story at 1× and test 2× separately, including a manual turn, first step, postcard, saved return and both rendering paths. Any automatic adjustment should yield to manual control.

Run `python -B game/qa/hemline_bearing.py verify` from the repository root with Pillow. This recomputes bounds and counts from the recorded cameras and samples, checks the controls and validates the six photos. With Playwright, Chrome and the original Hemline build available, `python -B game/qa/hemline_bearing.py capture --url http://127.0.0.1:7274` repeats the study and replaces the local archive.
