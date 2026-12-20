# Glasswing · The right edge of the clinic lamp

[Compare in Armenian](index.html) · [Moving players](lamp/README.md) · [Routes and shots](routes/README.md) · [All 24 worlds](checks/README.md)

At Cerulean Lift the clinic porters have fitted a second blue upright under the signal. Watch from Cyan 7 and Amber 2. At step 126 the old left upright explains why a shot stops at the glass from Cyan. At 130 the shot stops at the lamp from **either** side. The new right upright makes that edge visible. At 131 and 132 both players can still hit each other.

The [lamp](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/lisbon/fanlight.js) gains twelve triangles inside the old enclosure. All eight newly marked paths were already blocked. The frame or shaft now marks 1,226 of 2,376 blocked crossings. The remaining 1,150 still lack an intersecting visual marker. All 94,668 clear segments stay clear. Collision, aim, damage, movement and bot steering are unchanged.

## Choosing the width

The [six trials](motion/study.json) use the same four walks in WebGL and Canvas. Step through the wall approach in the viewer. The 14 mm upright vanishes at sample 4 of 61 in Canvas. Trial E, 16 mm, changes at least four pixels by more than 16 levels in a colour channel at every one of the 488 camera samples. A wider 18 mm upright covers more of the nearby moving figures. Its two additional marked lines also meet a different blocker first from Amber.

We left the **north side** open. On the Cyan 6 to Amber 1 crossing a tall northern bar cuts one WebGL figure from 24 to 16 pixels at step 341. A shorter bar still reduces an already tiny reverse view from four to three pixels on the other crossing. Revisit the north side from both directions before changing the artwork.

- The [60 photo pairs](index.html) cover 24 environment comparisons and 36 views of moving players. Open the HTML file alongside its folders. It also contains the eight camera sequences. [Desktop and narrow layout checks](viewer.json) include 320 px width.
- The chosen upright keeps all 224 successful shot recipients. All 3,584 readings on these controls retain visible pixels, with 80 losing one pixel. At step 130 the WebGL target seen by Cyan 7 drops from 58 to 57 pixels. No additional figure disappears in 2,240 focused comparisons. Step 123 already hides a rival in some settings. These are rendered samples, with no physical phone recognition test.
- Both teams kept their routes, cover and room access. The [two publications](routes/comparison.json) agree on 27,519 positions. The [signal](signal.json) retains all eleven instants on both renderers. Only the [current Signal relay view](../../../work/full-game/PrismYard.Server/wwwroot/assets/sector-atlas/16-front-now.webp) needed a new atlas photo. Three raw pixels changed before encoding. See [plate checks](plates.json) and [all sectors](atlas.json).
- In [local WebGL measurements](timing.json) each edition drew 2,160 frames at 800 × 450. The median went from 6.8 to 6.9 ms and the 95th percentile from 12.3 to 11.8 ms. Across 360 paired blocks the median difference was 0.0 ms. A second copy of the old game measured −0.05 ms against the first. This covers five views, three detail settings, two zooms and alternating load order on the test machine.

## Starting elsewhere

Use Git, Python 3.10+ and the .NET 10 SDK. Run these commands from the repository root on the Glasswing revision.

```powershell
python -B game/qa/glasswing_smoke.py
python tools/run_local.py --port 5081
```

In a second shell run `python -B game/qa/glasswing_smoke.py --url http://127.0.0.1:5081`. The [checker](../../../qa/glasswing_smoke.py) uses the Python standard library. The optional URL checks the running revisions and both changed files. Open [Cerulean Lift](http://127.0.0.1:5081/?world=lisbon). The [release](release.json) updates only this sector from `6f6ac17a` to `74997de1` against Keelson `b3a7eed6`. A [clean launch](portable.json) from tracked files reproduced all 24 revisions. The [local walk](live.json) covers keyboard and emulated touch, resuming, replaying and reloading.

For the detailed offline checks run `python -B -X utf8 game/qa/glasswing_routes.py verify` and `python -B -X utf8 game/qa/glasswing_lamp.py verify`. The latter needs Pillow and Playwright. To retest the [viewer](../../../qa/glasswing_viewer.py) in Chrome, run `python -B -X utf8 game/qa/glasswing_viewer.py` in a disposable checkout. It writes a fresh viewer report.

## Repeating the camera work

Use independent local servers for Keelson and Glasswing. Set `$before` and `$after` to their base URLs. Use the recorded Chrome version, Pillow and Playwright for pixel comparisons. Exact results can depend on renderer and hardware. The pilot option intercepts the old lamp module only in isolated browser pages.

```powershell
$out = '.local-check/glasswing-photos'
New-Item -ItemType Directory -Force -Path "$out/motion"
Copy-Item game/verification/arda-worlds/glasswing/motion/study.json "$out/motion/"
python -B -X utf8 game/qa/glasswing_motion.py $before $after "$out/motion" --pilots
python -B -X utf8 game/qa/glasswing_views.py $before $after "$out/views"
python -B -X utf8 game/qa/glasswing_atlas.py $before $after "$out/plates.json"
python -B -X utf8 game/qa/glasswing_cost.py $before $after "$out/timing.json"
```
